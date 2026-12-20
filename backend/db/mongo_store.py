"""
MongoDB Persistence Layer for The Last Alibi.
Manages all required collections:
- reference_cases (real-world reference dataset, isolated from fictional cases)
- generated_cases
- suspects
- evidence
- locations
- timelines
- game_sessions
- player_progress
- case_history
- generation_metadata

Gracefully falls back to in-memory storage when MongoDB is unavailable.
"""

import logging
import os
import time
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

COLLECTIONS = [
    "reference_cases",
    "generated_cases",
    "suspects",
    "evidence",
    "locations",
    "timelines",
    "game_sessions",
    "player_progress",
    "case_history",
    "generation_metadata",
    "case_images",
    "users",
    "player_profiles",
    "case_attempts",
    "player_case_scores",
]


class MongoStore:
    def __init__(self, uri: Optional[str] = None, db_name: Optional[str] = None):
        self.uri = uri or os.getenv("MONGO_URI", "mongodb://localhost:27017/")
        self.db_name = db_name or os.getenv("MONGO_DB_NAME", "the_last_alibi")
        self.client = None
        self.db = None
        self.connected = False
        self.last_error: Optional[str] = None
        self._connect()

    def _connect(self) -> None:
        require_mongo = os.getenv("REQUIRE_MONGO", "").lower() == "true"
        timeout_ms = int(os.getenv("MONGO_TIMEOUT_MS", "5000"))
        try:
            from pymongo import MongoClient
            self.client = MongoClient(self.uri, serverSelectionTimeoutMS=timeout_ms)
            self.client.admin.command("ping")
            self.db = self.client[self.db_name]
            self.connected = True
            self._ensure_indexes()
            logger.info(f"Connected to MongoDB database '{self.db_name}'.")
        except Exception as exc:
            self.connected = False
            self.db = None
            self.last_error = str(exc)
            if require_mongo:
                logger.error(f"MongoDB connection failed while REQUIRE_MONGO=true: {exc}")
                raise RuntimeError(f"Required MongoDB connection failed: {exc}") from exc
            logger.warning(f"MongoDB unavailable ({exc}); running with in-memory fallback.")

    def _ensure_indexes(self) -> None:
        if not self.connected or self.db is None:
            return
        try:
            self.db["reference_cases"].create_index("case_id", unique=True)
            self.db["generated_cases"].create_index("case_id", unique=True)
            self.db["suspects"].create_index([("case_id", 1), ("id", 1)], unique=True)
            self.db["evidence"].create_index([("case_id", 1), ("id", 1)], unique=True)
            self.db["locations"].create_index([("case_id", 1), ("id", 1)], unique=True)
            self.db["timelines"].create_index("case_id", unique=True)
            self.db["game_sessions"].create_index("session_id", unique=True)
            self.db["player_progress"].create_index([("session_id", 1), ("case_id", 1)], unique=True)
            self.db["case_history"].create_index("case_id", unique=True)
            self.db["generation_metadata"].create_index("case_id", unique=True)
            self.db["case_images"].create_index([("case_id", 1), ("entity_type", 1), ("entity_id", 1)], unique=True)
            self.db["users"].create_index("user_id", unique=True)
            self.db["users"].create_index("email_lower", unique=True)
            self.db["users"].create_index("username_lower", unique=True)
            self.db["player_profiles"].create_index("user_id", unique=True)
            self.db["case_attempts"].create_index("attempt_id", unique=True)
            self.db["case_attempts"].create_index([("user_id", 1), ("completed_at", -1)])
            self.db["case_attempts"].create_index([("user_id", 1), ("session_id", 1)])
            self.db["player_case_scores"].create_index([("user_id", 1), ("case_id", 1)], unique=True)
        except Exception as exc:
            logger.debug(f"Index creation note: {exc}")

    def get_status(self) -> Dict[str, Any]:
        counts = {}
        if self.connected and self.db is not None:
            for col in COLLECTIONS:
                try:
                    counts[col] = self.db[col].count_documents({})
                except Exception:
                    counts[col] = -1
        return {
            "connected": self.connected,
            "database": self.db_name,
            "error": self.last_error if not self.connected else None,
            "collections": counts,
        }

    def sync_reference_cases(self, cases: List[Dict[str, Any]]) -> int:
        if not self.connected or self.db is None or not cases:
            return 0
        count = 0
        for rec in cases:
            cid = rec.get("case_id")
            if not cid:
                continue
            doc = dict(rec)
            doc["record_scope"] = "real_world_reference"
            self.db["reference_cases"].update_one({"case_id": cid}, {"$set": doc}, upsert=True)
            count += 1
        return count

    def save_generated_case(self, case_data: Dict[str, Any]) -> bool:
        if not self.connected or self.db is None:
            return False
        cid = case_data["case_id"]
        try:
            doc = dict(case_data)
            doc["record_scope"] = "fictional_generated"
            self.db["generated_cases"].update_one({"case_id": cid}, {"$set": doc}, upsert=True)

            for sid, s in (case_data.get("suspects") or {}).items():
                s_doc = dict(s, case_id=cid)
                self.db["suspects"].update_one({"case_id": cid, "id": sid}, {"$set": s_doc}, upsert=True)

            for eid, e in (case_data.get("clues") or {}).items():
                e_doc = dict(e, case_id=cid)
                self.db["evidence"].update_one({"case_id": cid, "id": eid}, {"$set": e_doc}, upsert=True)

            for lid, loc in (case_data.get("locations") or {}).items():
                l_doc = dict(loc, case_id=cid)
                self.db["locations"].update_one({"case_id": cid, "id": lid}, {"$set": l_doc}, upsert=True)

            sol = case_data.get("solution") or {}
            self.db["timelines"].update_one(
                {"case_id": cid},
                {"$set": {"case_id": cid, "timeline": sol.get("timeline", ""), "timelineSteps": sol.get("timelineSteps", [])}},
                upsert=True,
            )

            story = case_data.get("story") or {}
            self.db["case_history"].update_one(
                {"case_id": cid},
                {
                    "$set": {
                        "case_id": cid,
                        "title": story.get("title", ""),
                        "caseName": story.get("caseName", ""),
                        "difficulty": case_data.get("difficulty", "medium"),
                        "settingId": story.get("settingId", ""),
                        "locationName": story.get("locationName", ""),
                        "mysteryType": case_data.get("mystery_pattern", ""),
                        "suspectCount": len(case_data.get("suspects") or {}),
                        "clueCount": len(case_data.get("clues") or {}),
                        "generation_source": case_data.get("generation_source", "procedural"),
                        "created_at": case_data.get("created_at", time.time()),
                    }
                },
                upsert=True,
            )

            gen_meta = dict(case_data.get("generation_metadata") or {})
            gen_meta.update({
                "case_id": cid,
                "validation": case_data.get("validation"),
                "generation_telemetry": case_data.get("generation_telemetry"),
                "generation_source": case_data.get("generation_source"),
                "created_at": case_data.get("created_at", time.time()),
            })
            self.db["generation_metadata"].update_one({"case_id": cid}, {"$set": gen_meta}, upsert=True)
            return True
        except Exception as exc:
            logger.warning(f"Failed to persist generated case '{cid}' to MongoDB: {exc}")
            return False

    def get_generated_case(self, case_id: str) -> Optional[Dict[str, Any]]:
        if not self.connected or self.db is None:
            return None
        doc = self.db["generated_cases"].find_one({"case_id": case_id}, {"_id": 0})
        return doc

    def list_case_history(self, limit: int = 25) -> List[Dict[str, Any]]:
        if not self.connected or self.db is None:
            return []
        cursor = self.db["case_history"].find({}, {"_id": 0}).sort("created_at", -1).limit(limit)
        return list(cursor)

    def save_session(self, session: Dict[str, Any]) -> bool:
        if not self.connected or self.db is None:
            return False
        try:
            sid = session["session_id"]
            cid = session["case_id"]
            self.db["game_sessions"].update_one({"session_id": sid}, {"$set": dict(session)}, upsert=True)
            self.db["player_progress"].update_one(
                {"session_id": sid, "case_id": cid},
                {
                    "$set": {
                        "session_id": sid,
                        "case_id": cid,
                        "discovered_clues": session.get("discovered_clues", []),
                        "inspected_hotspots": session.get("inspected_hotspots", []),
                        "hints_used": session.get("hints_used", 0),
                        "game_status": session.get("game_status", "investigating"),
                        "updated_at": time.time(),
                    }
                },
                upsert=True,
            )
            return True
        except Exception as exc:
            logger.warning(f"Failed to save session to MongoDB: {exc}")
            return False

    def get_session(self, session_id: str, case_id: str) -> Optional[Dict[str, Any]]:
        if not self.connected or self.db is None:
            return None
        return self.db["game_sessions"].find_one({"session_id": session_id, "case_id": case_id}, {"_id": 0})

    def save_image_metadata(self, record: Dict[str, Any]) -> bool:
        if not self.connected or self.db is None:
            return False
        try:
            self.db["case_images"].update_one(
                {
                    "case_id": record["case_id"],
                    "entity_type": record["entity_type"],
                    "entity_id": record["entity_id"],
                },
                {"$set": dict(record)},
                upsert=True,
            )
            return True
        except Exception as exc:
            logger.warning(f"Failed to save image metadata to MongoDB: {exc}")
            return False

    def get_case_images_metadata(self, case_id: str) -> List[Dict[str, Any]]:
        if not self.connected or self.db is None:
            return []
        try:
            return list(self.db["case_images"].find({"case_id": case_id}, {"_id": 0}))
        except Exception as exc:
            logger.warning(f"Failed to read image metadata from MongoDB: {exc}")
            return []


_STORE_INSTANCE: Optional[MongoStore] = None


def get_mongo_store() -> MongoStore:
    global _STORE_INSTANCE
    if _STORE_INSTANCE is None:
        _STORE_INSTANCE = MongoStore()
    return _STORE_INSTANCE
