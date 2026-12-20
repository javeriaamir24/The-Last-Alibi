import React, { useState, useEffect, useCallback } from "react";
import {
  X,
  Trophy,
  User,
  FolderOpen,
  LayoutDashboard,
  LogOut,
  Search,
  ChevronLeft,
  ChevronRight,
  Clock,
  CheckCircle2,
  XCircle,
  Loader2,
  Award,
  Shield,
  Feather,
  KeyRound,
  Compass,
  Briefcase,
} from "lucide-react";
import { api } from "../api";

const AVATAR_BADGES = {
  detective_1: { label: "Classic", Icon: Shield },
  detective_2: { label: "Night Watch", Icon: Compass },
  detective_3: { label: "Forensic", Icon: Search },
  detective_4: { label: "Archivist", Icon: Briefcase },
  inspector: { label: "Inspector", Icon: Award },
  noir_fedora: { label: "Shadow", Icon: KeyRound },
};

function AvatarGlyph({ id, className = "w-5 h-5 text-[#d4a853]" }) {
  const Icon = AVATAR_BADGES[id]?.Icon || Feather;
  return <Icon className={className} />;
}

function fmtDuration(sec) {
  const s = Math.max(0, Math.round(sec || 0));
  if (s < 60) return `${s}s`;
  const m = Math.floor(s / 60);
  const rem = s % 60;
  return `${m}m ${rem}s`;
}

function fmtDate(ts) {
  if (!ts) return "—";
  return new Date(ts * 1000).toLocaleDateString(undefined, { month: "short", day: "numeric", year: "numeric" });
}

export function PlayerHubModal({
  initialTab = "dashboard",
  currentUser = null,
  onClose,
  onLogout,
  onProfileUpdated,
  onOpenAuth,
}) {
  const [tab, setTab] = useState(currentUser ? initialTab : "leaderboard");
  const [profile, setProfile] = useState(null);
  const [cases, setCases] = useState([]);
  const [selectedAttempt, setSelectedAttempt] = useState(null);
  const [lbData, setLbData] = useState({ entries: [], total: 0, page: 1, total_pages: 1 });
  const [myRank, setMyRank] = useState(null);
  const [timeframe, setTimeframe] = useState("all_time");
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(false);
  const [persistenceMode, setPersistenceMode] = useState(null);

  const loadLeaderboard = useCallback(async () => {
    setLoading(true);
    try {
      const data = await api.getLeaderboard({ timeframe, search, page, limit: 10 });
      setLbData(data);
      setPersistenceMode(data.persistence_mode || null);
      if (currentUser) {
        const mr = await api.getMyLeaderboardRank(timeframe).catch(() => null);
        setMyRank(mr?.entry || null);
      }
    } finally {
      setLoading(false);
    }
  }, [timeframe, search, page, currentUser]);

  const loadPlayerData = useCallback(async () => {
    if (!currentUser) return;
    setLoading(true);
    try {
      const [pRes, cRes] = await Promise.all([api.getProfile(), api.getPlayerCases()]);
      setProfile(pRes?.profile || null);
      setCases(cRes?.cases || []);
      setPersistenceMode(pRes?.persistence_mode || null);
    } finally {
      setLoading(false);
    }
  }, [currentUser]);

  useEffect(() => {
    if (tab === "leaderboard") {
      loadLeaderboard();
    } else if (currentUser) {
      loadPlayerData();
    }
  }, [tab, currentUser, loadLeaderboard, loadPlayerData]);

  const handleAvatarChange = async (newAvatar) => {
    if (!currentUser) return;
    const res = await api.updateProfile({ avatar: newAvatar });
    if (res?.profile) setProfile(res.profile);
    if (res?.user) onProfileUpdated?.(res.user, res.profile);
  };

  const navTabs = [
    ...(currentUser
      ? [
          { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
          { id: "profile", label: "My Profile", icon: User },
          { id: "cases", label: "My Cases", icon: FolderOpen },
        ]
      : []),
    { id: "leaderboard", label: "Leaderboard", icon: Trophy },
  ];

  const podium = lbData.page === 1 && !search ? lbData.entries.slice(0, 3) : [];

  return (
    <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-3 sm:p-4">
      <div className="w-full max-w-4xl max-h-[90dvh] flex flex-col bg-[#14151a] border border-[#2a2c34] rounded-xl overflow-hidden shadow-2xl animate-noir-enter">
        {/* Header */}
        <div className="px-5 py-3.5 border-b border-[#2a2c34] flex items-center justify-between gap-4 shrink-0">
          <div className="flex items-center gap-3">
            <h3 className="font-display text-lg sm:text-xl font-bold text-[#f3efe6]">
              Detective Bureau Records
            </h3>
            {persistenceMode && (
              <span
                className={`hidden sm:inline px-2 py-0.5 rounded font-mono text-[10px] border ${
                  persistenceMode === "mongodb"
                    ? "border-[#2f855a]/60 text-[#68d391] bg-[#0f1f17]"
                    : "border-[#d4a853]/50 text-[#d4a853] bg-[#1a1710]"
                }`}
              >
                {persistenceMode === "mongodb" ? "MongoDB" : "In-Memory Fallback"}
              </span>
            )}
          </div>
          <div className="flex items-center gap-2">
            {currentUser ? (
              <button
                onClick={onLogout}
                className="px-2.5 py-1.5 rounded-lg bg-[#1e2026] hover:bg-[#2a2c34] text-xs text-[#c7c2b6] flex items-center gap-1.5 cursor-pointer"
              >
                <LogOut className="w-3.5 h-3.5" /> Logout
              </button>
            ) : (
              <button
                onClick={onOpenAuth}
                className="px-3 py-1.5 rounded-lg bg-[#d4a853] text-[#0b0c0e] text-xs font-semibold cursor-pointer"
              >
                Login / Register
              </button>
            )}
            <button
              onClick={onClose}
              className="p-1.5 rounded-lg text-[#a19e96] hover:text-[#f3efe6] hover:bg-[#1e2026] cursor-pointer"
              aria-label="Close"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Tabs */}
        <div className="px-5 py-2 border-b border-[#2a2c34] flex items-center gap-2 overflow-x-auto shrink-0 bg-[#111216]">
          {navTabs.map((t) => {
            const Icon = t.icon;
            return (
              <button
                key={t.id}
                onClick={() => { setTab(t.id); setSelectedAttempt(null); }}
                className={`px-3 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 whitespace-nowrap cursor-pointer ${
                  tab === t.id
                    ? "bg-[#d4a853] text-[#0b0c0e]"
                    : "text-[#a19e96] hover:text-[#f3efe6] hover:bg-[#1b1d24]"
                }`}
              >
                <Icon className="w-3.5 h-3.5" /> {t.label}
              </button>
            );
          })}
        </div>

        {/* Body */}
        <div className="flex-1 min-h-0 overflow-y-auto p-5 space-y-4">
          {loading && (
            <div className="py-8 flex items-center justify-center gap-2 text-xs text-[#a19e96]">
              <Loader2 className="w-4 h-4 animate-spin text-[#d4a853]" /> Loading bureau records...
            </div>
          )}

          {!loading && tab === "dashboard" && currentUser && profile && (
            <div className="space-y-4">
              <div className="p-4 rounded-xl bg-[#111216] border border-[#2a2c34] flex flex-wrap items-center justify-between gap-3">
                <div className="flex items-center gap-3">
                  <div className="w-12 h-12 rounded-full bg-[#1e2026] border border-[#d4a853]/50 flex items-center justify-center">
                    <AvatarGlyph id={profile.avatar} className="w-6 h-6 text-[#d4a853]" />
                  </div>
                  <div>
                    <div className="text-xs font-mono text-[#d4a853]">Welcome back</div>
                    <div className="font-display text-xl font-bold text-[#f3efe6]">{profile.username}</div>
                  </div>
                </div>
                <div className="text-right font-mono">
                  <div className="text-[11px] text-[#a19e96]">Global Rank</div>
                  <div className="text-lg font-bold text-[#d4a853]">
                    {profile.rank ? `#${profile.rank}` : "Unranked"}
                  </div>
                </div>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                {[
                  { label: "Total Points", value: profile.total_points },
                  { label: "Cases Solved", value: profile.total_cases_solved },
                  { label: "Cases Attempted", value: profile.total_cases_attempted },
                  { label: "Accuracy", value: `${profile.accuracy_percentage}%` },
                ].map((stat) => (
                  <div key={stat.label} className="p-3.5 rounded-xl bg-[#111216] border border-[#2a2c34]">
                    <div className="text-[11px] font-mono text-[#a19e96]">{stat.label}</div>
                    <div className="font-display text-2xl font-bold text-[#f3efe6] mt-1 tabular-nums">
                      {stat.value}
                    </div>
                  </div>
                ))}
              </div>

              <div className="space-y-2">
                <div className="text-xs font-mono text-[#d4a853] flex items-center gap-1.5">
                  <Award className="w-3.5 h-3.5" /> Bureau Distinctions
                </div>
                <div className="flex flex-wrap gap-2">
                  {profile.total_cases_solved >= 1 && (
                    <span className="px-2.5 py-1 rounded-full bg-[#1a1710] border border-[#d4a853]/60 text-[11px] text-[#d4a853]">
                      First Case Closed
                    </span>
                  )}
                  {profile.total_cases_solved >= 3 && (
                    <span className="px-2.5 py-1 rounded-full bg-[#1a1710] border border-[#d4a853]/60 text-[11px] text-[#d4a853]">
                      Veteran Investigator
                    </span>
                  )}
                  {profile.accuracy_percentage >= 80 && profile.total_accusations >= 2 && (
                    <span className="px-2.5 py-1 rounded-full bg-[#1a1710] border border-[#d4a853]/60 text-[11px] text-[#d4a853]">
                      Sharp Deduction
                    </span>
                  )}
                  {profile.total_cases_solved === 0 && (
                    <span className="text-xs text-[#a19e96]">Solve your first case to earn distinctions.</span>
                  )}
                </div>
              </div>

              <div className="space-y-2">
                <div className="text-xs font-mono text-[#a19e96]">Recent Investigations</div>
                {cases.length === 0 ? (
                  <p className="text-xs text-[#a19e96]">No investigations recorded yet.</p>
                ) : (
                  <div className="space-y-2">
                    {cases.slice(0, 4).map((c) => (
                      <div
                        key={c.attempt_id}
                        className="p-3 rounded-lg bg-[#111216] border border-[#2a2c34] flex items-center justify-between gap-2 text-xs"
                      >
                        <div>
                          <div className="font-semibold text-[#f3efe6]">{c.case_title}</div>
                          <div className="text-[#a19e96] capitalize">
                            {c.difficulty} · {c.status} · {fmtDate(c.started_at)}
                          </div>
                        </div>
                        <div className="font-mono font-bold text-[#d4a853] tabular-nums">
                          {c.score_earned} pts
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          )}

          {!loading && tab === "profile" && currentUser && profile && (
            <div className="space-y-4">
              <div className="p-4 rounded-xl bg-[#111216] border border-[#2a2c34] space-y-3">
                <div className="flex items-center gap-3">
                  <div className="w-14 h-14 rounded-full bg-[#1e2026] border border-[#d4a853]/60 flex items-center justify-center">
                    <AvatarGlyph id={profile.avatar} className="w-7 h-7 text-[#d4a853]" />
                  </div>
                  <div>
                    <div className="font-display text-xl font-bold text-[#f3efe6]">{profile.username}</div>
                    <div className="text-xs text-[#a19e96]">{profile.email}</div>
                    <div className="text-[11px] font-mono text-[#a19e96] mt-0.5">
                      Registered {fmtDate(profile.created_at)}
                    </div>
                  </div>
                </div>
                <div>
                  <div className="text-[11px] font-mono text-[#a19e96] mb-1.5">Choose Badge Avatar</div>
                  <div className="flex flex-wrap gap-2">
                    {Object.entries(AVATAR_BADGES).map(([id, meta]) => (
                      <button
                        key={id}
                        onClick={() => handleAvatarChange(id)}
                        className={`px-3 py-1.5 rounded-lg border text-xs flex items-center gap-1.5 cursor-pointer ${
                          profile.avatar === id
                            ? "border-[#d4a853] bg-[#1a1710] text-[#d4a853]"
                            : "border-[#2a2c34] bg-[#0b0c0e] text-[#c7c2b6] hover:border-[#4b4f5c]"
                        }`}
                      >
                        <AvatarGlyph id={id} className="w-3.5 h-3.5" />
                        <span>{meta.label}</span>
                      </button>
                    ))}
                  </div>
                </div>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 text-xs">
                {[
                  ["Best Case Score", profile.best_score],
                  ["Average Score", profile.average_score],
                  ["Total Hints Used", profile.total_hints_used],
                  ["Total Accusations", profile.total_accusations],
                  ["Correct Accusations", profile.correct_accusations],
                  ["Failed Cases", profile.total_failed_cases],
                ].map(([label, val]) => (
                  <div key={label} className="p-3 rounded-lg bg-[#111216] border border-[#2a2c34]">
                    <div className="text-[#a19e96] font-mono text-[10px]">{label}</div>
                    <div className="text-lg font-bold text-[#f3efe6] mt-0.5 tabular-nums">{val}</div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {!loading && tab === "cases" && currentUser && (
            selectedAttempt ? (
              <div className="space-y-3">
                <button
                  onClick={() => setSelectedAttempt(null)}
                  className="text-xs text-[#d4a853] hover:underline cursor-pointer flex items-center gap-1"
                >
                  <ChevronLeft className="w-3.5 h-3.5" /> Back to Case History
                </button>
                <div className="p-4 rounded-xl bg-[#111216] border border-[#2a2c34] space-y-3">
                  <div className="flex items-center justify-between gap-2">
                    <h4 className="font-display text-lg font-bold text-[#f3efe6]">
                      {selectedAttempt.case_title}
                    </h4>
                    <span className="px-2 py-0.5 rounded text-[11px] font-mono uppercase border border-[#2a2c34] text-[#d4a853]">
                      {selectedAttempt.status}
                    </span>
                  </div>
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs">
                    <div><span className="text-[#a19e96]">Difficulty:</span> <span className="capitalize text-[#f3efe6]">{selectedAttempt.difficulty}</span></div>
                    <div><span className="text-[#a19e96]">Mode:</span> <span className="uppercase text-[#f3efe6]">{selectedAttempt.generation_mode}</span></div>
                    <div><span className="text-[#a19e96]">Evidence:</span> <span className="text-[#f3efe6]">{selectedAttempt.evidence_discovered}</span></div>
                    <div><span className="text-[#a19e96]">Time:</span> <span className="text-[#f3efe6]">{fmtDuration(selectedAttempt.time_taken_seconds)}</span></div>
                  </div>
                  {selectedAttempt.score_breakdown && (
                    <div className="p-3 rounded-lg bg-[#0b0c0e] border border-[#2a2c34] text-xs font-mono space-y-1">
                      <div className="flex justify-between"><span>Murderer ID</span><span>+{selectedAttempt.score_breakdown.murderer_identification}</span></div>
                      <div className="flex justify-between"><span>Important Evidence</span><span>+{selectedAttempt.score_breakdown.important_evidence}</span></div>
                      <div className="flex justify-between"><span>Motive ID</span><span>+{selectedAttempt.score_breakdown.motive_identification}</span></div>
                      <div className="flex justify-between"><span>Timeline Explanation</span><span>+{selectedAttempt.score_breakdown.timeline_explanation}</span></div>
                      <div className="flex justify-between"><span>No-Hints Bonus</span><span>+{selectedAttempt.score_breakdown.no_hints_bonus}</span></div>
                      <div className="flex justify-between text-[#f87171]"><span>Hint Penalty</span><span>{selectedAttempt.score_breakdown.hint_penalty}</span></div>
                      <div className="flex justify-between border-t border-[#2a2c34] pt-1 text-[#d4a853] font-bold">
                        <span>Final Score (×{selectedAttempt.score_breakdown.difficulty_multiplier})</span>
                        <span>{selectedAttempt.score_breakdown.final_score} pts</span>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            ) : cases.length === 0 ? (
              <div className="py-10 text-center text-xs text-[#a19e96]">
                You haven&apos;t completed any investigations yet. Start a case to build your record!
              </div>
            ) : (
              <div className="space-y-2">
                {cases.map((c) => (
                  <button
                    key={c.attempt_id}
                    onClick={() => setSelectedAttempt(c)}
                    className="w-full text-left p-3.5 rounded-xl bg-[#111216] border border-[#2a2c34] hover:border-[#d4a853]/50 flex flex-wrap items-center justify-between gap-2 cursor-pointer"
                  >
                    <div className="flex items-center gap-2.5">
                      {c.status === "solved" ? (
                        <CheckCircle2 className="w-4 h-4 text-[#68d391] shrink-0" />
                      ) : c.status === "failed" ? (
                        <XCircle className="w-4 h-4 text-[#f87171] shrink-0" />
                      ) : (
                        <Clock className="w-4 h-4 text-[#d4a853] shrink-0" />
                      )}
                      <div>
                        <div className="text-sm font-semibold text-[#f3efe6]">{c.case_title}</div>
                        <div className="text-[11px] text-[#a19e96] capitalize">
                          {fmtDate(c.started_at)} · {c.difficulty} · {fmtDuration(c.time_taken_seconds)}
                        </div>
                      </div>
                    </div>
                    <div className="text-right font-mono">
                      <div className="text-sm font-bold text-[#d4a853] tabular-nums">{c.score_earned} pts</div>
                      {c.is_replay && (
                        <div className="text-[10px] text-[#a19e96]">Replay (Δ+{c.leaderboard_points_delta})</div>
                      )}
                    </div>
                  </button>
                ))}
              </div>
            )
          )}

          {!loading && tab === "leaderboard" && (
            <div className="space-y-4">
              {/* Controls */}
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex gap-1.5">
                  {[
                    { id: "all_time", label: "All Time" },
                    { id: "monthly", label: "Monthly" },
                    { id: "weekly", label: "Weekly" },
                  ].map((f) => (
                    <button
                      key={f.id}
                      onClick={() => { setTimeframe(f.id); setPage(1); }}
                      className={`px-3 py-1.5 rounded-lg text-xs border cursor-pointer ${
                        timeframe === f.id
                          ? "bg-[#d4a853] text-[#0b0c0e] border-[#d4a853] font-semibold"
                          : "bg-[#0b0c0e] text-[#a19e96] border-[#2a2c34]"
                      }`}
                    >
                      {f.label}
                    </button>
                  ))}
                </div>
                <div className="relative">
                  <Search className="w-3.5 h-3.5 text-[#a19e96] absolute left-2.5 top-1/2 -translate-y-1/2" />
                  <input
                    type="text"
                    value={search}
                    onChange={(e) => { setSearch(e.target.value); setPage(1); }}
                    placeholder="Search detective..."
                    className="pl-8 pr-3 py-1.5 rounded-lg bg-[#0b0c0e] border border-[#2a2c34] text-xs text-[#f3efe6] focus:outline-none focus:border-[#d4a853]"
                  />
                </div>
              </div>

              {myRank && (
                <div className="px-3.5 py-2 rounded-lg bg-[#1a1710] border border-[#d4a853]/50 flex items-center justify-between text-xs font-mono">
                  <span className="text-[#d4a853]">Your Standing: #{myRank.rank} ({myRank.username})</span>
                  <span className="text-[#f3efe6] font-bold">{myRank.total_points} pts</span>
                </div>
              )}

              {lbData.entries.length === 0 ? (
                <div className="py-10 text-center rounded-xl bg-[#111216] border border-[#2a2c34] text-xs text-[#a19e96]">
                  No detectives have completed a scored investigation for this period yet.
                </div>
              ) : (
                <>
                  {podium.length > 0 && (
                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                      {podium.map((p) => (
                        <div
                          key={p.user_id}
                          className={`p-3.5 rounded-xl border text-center ${
                            p.rank === 1
                              ? "bg-[#1a1710] border-[#d4a853]"
                              : "bg-[#111216] border-[#2a2c34]"
                          }`}
                        >
                          <div className="text-xs font-mono text-[#d4a853]">#{p.rank}</div>
                          <div className="flex justify-center my-1.5">
                            <AvatarGlyph id={p.avatar} className="w-6 h-6 text-[#d4a853]" />
                          </div>
                          <div className="font-display font-bold text-[#f3efe6] truncate">{p.username}</div>
                          <div className="text-sm font-mono font-bold text-[#d4a853] tabular-nums mt-0.5">
                            {p.total_points} pts
                          </div>
                          <div className="text-[10px] text-[#a19e96] mt-0.5">
                            {p.solved_cases} solved · {p.accuracy}% acc
                          </div>
                        </div>
                      ))}
                    </div>
                  )}

                  <div className="overflow-x-auto rounded-xl border border-[#2a2c34]">
                    <table className="w-full text-xs text-left">
                      <thead className="bg-[#111216] text-[#a19e96] font-mono text-[10px] uppercase">
                        <tr>
                          <th className="px-3 py-2">Rank</th>
                          <th className="px-3 py-2">Detective</th>
                          <th className="px-3 py-2 text-right">Points</th>
                          <th className="px-3 py-2 text-right">Solved</th>
                          <th className="px-3 py-2 text-right">Accuracy</th>
                          <th className="px-3 py-2 text-right">Avg Score</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-[#2a2c34]">
                        {lbData.entries.map((row) => {
                          const isMe = currentUser && row.user_id === currentUser.user_id;
                          return (
                            <tr key={row.user_id} className={isMe ? "bg-[#1a1710]/70" : "bg-[#14151a]"}>
                              <td className="px-3 py-2 font-mono font-bold text-[#d4a853]">#{row.rank}</td>
                              <td className="px-3 py-2 font-medium text-[#f3efe6]">
                                <span className="inline-flex items-center gap-1.5">
                                  <AvatarGlyph id={row.avatar} className="w-3.5 h-3.5 text-[#d4a853]" />
                                  <span>{row.username}</span>
                                </span>
                              </td>
                              <td className="px-3 py-2 text-right font-mono font-bold text-[#d4a853] tabular-nums">{row.total_points}</td>
                              <td className="px-3 py-2 text-right font-mono text-[#c7c2b6] tabular-nums">{row.solved_cases}</td>
                              <td className="px-3 py-2 text-right font-mono text-[#c7c2b6] tabular-nums">{row.accuracy}%</td>
                              <td className="px-3 py-2 text-right font-mono text-[#c7c2b6] tabular-nums">{row.average_score}</td>
                            </tr>
                          );
                        })}
                      </tbody>
                    </table>
                  </div>

                  {lbData.total_pages > 1 && (
                    <div className="flex items-center justify-center gap-3 text-xs">
                      <button
                        disabled={page <= 1}
                        onClick={() => setPage((p) => Math.max(1, p - 1))}
                        className="px-2.5 py-1 rounded border border-[#2a2c34] disabled:opacity-40 cursor-pointer flex items-center gap-1"
                      >
                        <ChevronLeft className="w-3.5 h-3.5" /> Prev
                      </button>
                      <span className="font-mono text-[#a19e96]">
                        Page {page} / {lbData.total_pages}
                      </span>
                      <button
                        disabled={page >= lbData.total_pages}
                        onClick={() => setPage((p) => Math.min(lbData.total_pages, p + 1))}
                        className="px-2.5 py-1 rounded border border-[#2a2c34] disabled:opacity-40 cursor-pointer flex items-center gap-1"
                      >
                        Next <ChevronRight className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  )}
                </>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default PlayerHubModal;
