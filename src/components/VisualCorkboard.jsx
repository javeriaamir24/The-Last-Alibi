import React, { useState, useRef, useEffect } from "react";
import { CharacterPortrait } from "./CharacterPortrait";
import {
  Link2,
  Plus,
  Trash2,
  X,
  StickyNote,
  FileSearch,
  Sparkles,
  GripVertical,
  Pin,
  FolderPlus,
} from "lucide-react";

const CARD_WIDTH = 188;
const CARD_HEIGHT = 112;

export function VisualCorkboard({
  discoveredClues = [],
  suspects = [],
  boardState = { nodes: [], edges: [] },
  boardLinks = [],
  onChangeBoard,
}) {
  const boardRef = useRef(null);
  const dragStateRef = useRef(null);

  const [nodes, setNodes] = useState(() => boardState?.nodes || []);
  const [edges, setEdges] = useState(() => boardState?.edges || []);
  const [connectingFromId, setConnectingFromId] = useState(null);
  const [pointerPos, setPointerPos] = useState(null);
  const [noteInput, setNoteInput] = useState("");
  const [editingEdgeId, setEditingEdgeId] = useState(null);
  const [edgeLabelDraft, setEdgeLabelDraft] = useState("");
  const [editingNoteId, setEditingNoteId] = useState(null);
  const [noteTextDraft, setNoteTextDraft] = useState("");
  const [activeBoardModal, setActiveBoardModal] = useState(null); // "tray" | "note" | null

  useEffect(() => {
    setNodes(boardState?.nodes || []);
    setEdges(boardState?.edges || []);
  }, [boardState]);

  const commitBoard = (nextNodes, nextEdges) => {
    setNodes(nextNodes);
    setEdges(nextEdges);
    const derivedLinks = [];
    nextEdges.forEach((edge) => {
      const n1 = nextNodes.find((n) => n.id === edge.fromNodeId);
      const n2 = nextNodes.find((n) => n.id === edge.toNodeId);
      if (!n1 || !n2) return;
      if (n1.type === "clue" && n2.type === "suspect") {
        derivedLinks.push({ clueId: n1.refId, suspectId: n2.refId, label: edge.label || "" });
      } else if (n2.type === "clue" && n1.type === "suspect") {
        derivedLinks.push({ clueId: n2.refId, suspectId: n1.refId, label: edge.label || "" });
      }
    });
    onChangeBoard(derivedLinks, { nodes: nextNodes, edges: nextEdges });
  };

  const getBoardBounds = () => {
    const rect = boardRef.current?.getBoundingClientRect();
    return {
      width: rect?.width || 860,
      height: rect?.height || 480,
    };
  };

  const clampPos = (x, y) => {
    const { width, height } = getBoardBounds();
    return {
      x: Math.max(12, Math.min(Math.max(12, width - CARD_WIDTH - 12), Math.round(x))),
      y: Math.max(12, Math.min(Math.max(12, height - CARD_HEIGHT - 12), Math.round(y))),
    };
  };

  const isPinned = (type, refId) =>
    nodes.some((n) => n.type === type && n.refId === refId);

  const pinItem = (type, refId, customPos = null) => {
    if (type !== "note" && isPinned(type, refId)) return;
    const idx = nodes.length;
    const defaultX = 28 + (idx % 4) * 205;
    const defaultY = 28 + Math.floor(idx / 4) * 140;
    const pos = clampPos(customPos?.x ?? defaultX, customPos?.y ?? defaultY);

    let newNode = null;
    if (type === "clue") {
      const clue = discoveredClues.find((c) => c.id === refId);
      if (!clue) return;
      newNode = {
        id: `clue_${clue.id}`,
        type: "clue",
        refId: clue.id,
        title: clue.name,
        subtitle: clue.category || "Forensic",
        body: clue.shortDesc,
        x: pos.x,
        y: pos.y,
      };
    } else if (type === "suspect") {
      const suspect = suspects.find((s) => s.id === refId);
      if (!suspect) return;
      newNode = {
        id: `suspect_${suspect.id}`,
        type: "suspect",
        refId: suspect.id,
        title: suspect.name,
        subtitle: suspect.role,
        body: `"${suspect.publicAlibi}"`,
        x: pos.x,
        y: pos.y,
      };
    } else if (type === "note") {
      const clean = (refId || "").trim();
      if (!clean) return;
      newNode = {
        id: `note_${Date.now()}_${Math.random().toString(36).slice(2, 6)}`,
        type: "note",
        refId: `note_${Date.now()}`,
        title: "Hypothesis Note",
        subtitle: "Detective Note",
        body: clean,
        x: pos.x,
        y: pos.y,
      };
    }

    if (newNode) {
      commitBoard([...nodes, newNode], edges);
    }
  };

  const handleAutoPopulate = () => {
    const nextNodes = [...nodes];
    let sCount = 0;
    suspects.forEach((s) => {
      if (!nextNodes.some((n) => n.type === "suspect" && n.refId === s.id)) {
        const pos = clampPos(24 + sCount * 204, 24);
        nextNodes.push({
          id: `suspect_${s.id}`,
          type: "suspect",
          refId: s.id,
          title: s.name,
          subtitle: s.role,
          body: `"${s.publicAlibi}"`,
          x: pos.x,
          y: pos.y,
        });
        sCount += 1;
      }
    });

    let cCount = 0;
    discoveredClues.forEach((c) => {
      if (!nextNodes.some((n) => n.type === "clue" && n.refId === c.id)) {
        const row = Math.floor(cCount / 4);
        const col = cCount % 4;
        const pos = clampPos(24 + col * 204, 180 + row * 130);
        nextNodes.push({
          id: `clue_${c.id}`,
          type: "clue",
          refId: c.id,
          title: c.name,
          subtitle: c.category || "Forensic",
          body: c.shortDesc,
          x: pos.x,
          y: pos.y,
        });
        cCount += 1;
      }
    });

    commitBoard(nextNodes, edges);
  };

  const handleRemoveNode = (nodeId) => {
    const nextNodes = nodes.filter((n) => n.id !== nodeId);
    const nextEdges = edges.filter((e) => e.fromNodeId !== nodeId && e.toNodeId !== nodeId);
    if (connectingFromId === nodeId) setConnectingFromId(null);
    commitBoard(nextNodes, nextEdges);
  };

  const handleCardPointerDown = (e, node) => {
    if (e.target.closest("button, input, textarea")) return;
    if (connectingFromId) {
      handleNodeConnectClick(node.id);
      return;
    }
    e.preventDefault();
    const rect = boardRef.current?.getBoundingClientRect();
    if (!rect) return;
    dragStateRef.current = {
      nodeId: node.id,
      offsetX: e.clientX - rect.left - node.x,
      offsetY: e.clientY - rect.top - node.y,
    };
    e.currentTarget.setPointerCapture?.(e.pointerId);
  };

  const handleBoardPointerMove = (e) => {
    const rect = boardRef.current?.getBoundingClientRect();
    if (!rect) return;
    const relX = e.clientX - rect.left;
    const relY = e.clientY - rect.top;

    if (connectingFromId) {
      setPointerPos({ x: relX, y: relY });
    }

    if (dragStateRef.current) {
      const { nodeId, offsetX, offsetY } = dragStateRef.current;
      const clamped = clampPos(relX - offsetX, relY - offsetY);
      setNodes((prev) =>
        prev.map((n) => (n.id === nodeId ? { ...n, x: clamped.x, y: clamped.y } : n))
      );
    }
  };

  const handleBoardPointerUp = () => {
    if (dragStateRef.current) {
      dragStateRef.current = null;
      commitBoard(nodes, edges);
    }
  };

  const handleNodeConnectClick = (targetNodeId) => {
    if (!connectingFromId) {
      setConnectingFromId(targetNodeId);
      return;
    }
    if (connectingFromId === targetNodeId) {
      setConnectingFromId(null);
      setPointerPos(null);
      return;
    }
    const alreadyExists = edges.some(
      (ed) =>
        (ed.fromNodeId === connectingFromId && ed.toNodeId === targetNodeId) ||
        (ed.fromNodeId === targetNodeId && ed.toNodeId === connectingFromId)
    );
    if (!alreadyExists) {
      const newEdge = {
        id: `edge_${Date.now()}_${Math.random().toString(36).slice(2, 5)}`,
        fromNodeId: connectingFromId,
        toNodeId: targetNodeId,
        label: "Hypothesis Link",
      };
      commitBoard(nodes, [...edges, newEdge]);
    }
    setConnectingFromId(null);
    setPointerPos(null);
  };

  const handleBoardDrop = (e) => {
    e.preventDefault();
    const raw = e.dataTransfer.getData("application/json");
    if (!raw) return;
    try {
      const payload = JSON.parse(raw);
      const rect = boardRef.current?.getBoundingClientRect();
      if (!rect) return;
      pinItem(payload.type, payload.refId, {
        x: e.clientX - rect.left - CARD_WIDTH / 2,
        y: e.clientY - rect.top - 24,
      });
    } catch {
      // Ignore invalid drop payload
    }
  };

  const getPinAnchor = (node) => ({
    x: node.x + CARD_WIDTH / 2,
    y: node.y + 14,
  });

  const handleSaveEdgeLabel = (edgeId) => {
    const updated = edges.map((e) =>
      e.id === edgeId ? { ...e, label: edgeLabelDraft.trim() || "Hypothesis" } : e
    );
    commitBoard(nodes, updated);
    setEditingEdgeId(null);
  };

  const handleSaveNoteText = (nodeId) => {
    const updated = nodes.map((n) =>
      n.id === nodeId ? { ...n, body: noteTextDraft.trim() || n.body } : n
    );
    commitBoard(updated, edges);
    setEditingNoteId(null);
  };

  return (
    <div className="flex-1 min-h-0 flex flex-col gap-2.5">
      {/* Compact Board Action Bar */}
      <div className="shrink-0 flex flex-wrap items-center justify-between gap-2 px-4 py-2.5 rounded-xl bg-[#14151a] border border-[#2a2c34]">
        <div className="text-xs text-[#a19e96]">
          <strong className="font-display text-sm text-[#f3efe6] mr-2">Interactive Caseboard</strong>
          <span className="hidden md:inline">
            Drag cards freely · Click <strong className="text-[#d4a853]">Link</strong> on two items to draw connections
          </span>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => setActiveBoardModal("tray")}
            className="px-3 py-1.5 rounded-lg bg-[#1e2026] hover:bg-[#2a2c34] border border-[#2a2c34] text-xs font-medium text-[#f3efe6] flex items-center gap-1.5 cursor-pointer"
          >
            <FolderPlus className="w-3.5 h-3.5 text-[#d4a853]" />
            <span>Pin Clues & Suspects</span>
          </button>

          <button
            type="button"
            onClick={() => setActiveBoardModal("note")}
            className="px-3 py-1.5 rounded-lg bg-[#1e2026] hover:bg-[#2a2c34] border border-[#2a2c34] text-xs font-medium text-[#f3efe6] flex items-center gap-1.5 cursor-pointer"
          >
            <StickyNote className="w-3.5 h-3.5 text-[#d4a853]" />
            <span>Add Note</span>
          </button>

          <button
            type="button"
            onClick={handleAutoPopulate}
            className="px-3 py-1.5 rounded-lg bg-[#d4a853] hover:bg-[#e0b866] text-[#0b0c0e] text-xs font-semibold flex items-center gap-1.5 cursor-pointer"
          >
            <Sparkles className="w-3.5 h-3.5" />
            <span>Auto-Pin All</span>
          </button>

          {(nodes.length > 0 || edges.length > 0) && (
            <button
              type="button"
              onClick={() => {
                setConnectingFromId(null);
                commitBoard([], []);
              }}
              className="px-2.5 py-1.5 rounded-lg bg-[#1b1c22] hover:bg-[#252730] border border-[#2a2c34] text-xs text-[#a19e96] hover:text-[#f3efe6] flex items-center gap-1 cursor-pointer"
            >
              <Trash2 className="w-3.5 h-3.5" />
              <span>Clear</span>
            </button>
          )}
        </div>
      </div>

      {/* Full-Height Interactive Drag-and-Drop Corkboard Canvas */}
      <div
        ref={boardRef}
        onDragOver={(e) => e.preventDefault()}
        onDrop={handleBoardDrop}
        onPointerMove={handleBoardPointerMove}
        onPointerUp={handleBoardPointerUp}
        className="flex-1 min-h-[280px] sm:min-h-[340px] relative rounded-xl border border-[#2a2c34] overflow-hidden bg-[#101115] select-none touch-none"
      >
        <img
          src="/src/assets/images/noir_evidence_table_1797357193905.jpg"
          alt="Detective evidence corkboard backdrop"
          referrerPolicy="no-referrer"
          className="absolute inset-0 w-full h-full object-cover opacity-20 pointer-events-none"
        />
        <div
          className="absolute inset-0 pointer-events-none opacity-20"
          style={{
            backgroundImage: "radial-gradient(rgba(212,168,83,0.22) 1px, transparent 1px)",
            backgroundSize: "24px 24px",
          }}
        />

        {connectingFromId && (
          <div className="absolute top-3 left-1/2 -translate-x-1/2 z-30 px-3.5 py-1.5 rounded-lg bg-[#2a1215] border border-[#9f2b2b] text-xs text-[#f3efe6] flex items-center gap-2 shadow-lg">
            <Link2 className="w-3.5 h-3.5 text-[#f87171]" />
            <span>Select a second pinned item to draw a hypothesis link</span>
            <button
              type="button"
              onClick={() => {
                setConnectingFromId(null);
                setPointerPos(null);
              }}
              className="text-[#fca5a5] hover:underline ml-1 cursor-pointer"
            >
              Cancel
            </button>
          </div>
        )}

        <svg className="absolute inset-0 w-full h-full pointer-events-none z-10">
          {edges.map((edge) => {
            const n1 = nodes.find((n) => n.id === edge.fromNodeId);
            const n2 = nodes.find((n) => n.id === edge.toNodeId);
            if (!n1 || !n2) return null;
            const p1 = getPinAnchor(n1);
            const p2 = getPinAnchor(n2);
            return (
              <g key={edge.id}>
                <line
                  x1={p1.x}
                  y1={p1.y}
                  x2={p2.x}
                  y2={p2.y}
                  stroke="#9f2b2b"
                  strokeWidth="2.5"
                  strokeDasharray="6 3"
                />
                <circle cx={p1.x} cy={p1.y} r="4" fill="#d4a853" />
                <circle cx={p2.x} cy={p2.y} r="4" fill="#d4a853" />
              </g>
            );
          })}

          {connectingFromId && pointerPos && (() => {
            const src = nodes.find((n) => n.id === connectingFromId);
            if (!src) return null;
            const p1 = getPinAnchor(src);
            return (
              <line
                x1={p1.x}
                y1={p1.y}
                x2={pointerPos.x}
                y2={pointerPos.y}
                stroke="#d4a853"
                strokeWidth="2"
                strokeDasharray="4 4"
              />
            );
          })()}
        </svg>

        {edges.map((edge) => {
          const n1 = nodes.find((n) => n.id === edge.fromNodeId);
          const n2 = nodes.find((n) => n.id === edge.toNodeId);
          if (!n1 || !n2) return null;
          const p1 = getPinAnchor(n1);
          const p2 = getPinAnchor(n2);
          const midX = (p1.x + p2.x) / 2;
          const midY = (p1.y + p2.y) / 2;
          const isEditing = editingEdgeId === edge.id;

          return (
            <div
              key={`lbl_${edge.id}`}
              style={{ left: midX, top: midY }}
              className="absolute -translate-x-1/2 -translate-y-1/2 z-20"
            >
              {isEditing ? (
                <div className="flex items-center gap-1 bg-[#14151a] border border-[#d4a853] rounded px-1.5 py-0.5 shadow-xl">
                  <input
                    type="text"
                    value={edgeLabelDraft}
                    onChange={(e) => setEdgeLabelDraft(e.target.value)}
                    onKeyDown={(e) => e.key === "Enter" && handleSaveEdgeLabel(edge.id)}
                    autoFocus
                    className="w-28 bg-transparent text-[11px] text-[#f3efe6] focus:outline-none"
                  />
                  <button
                    type="button"
                    onClick={() => handleSaveEdgeLabel(edge.id)}
                    className="text-[10px] font-mono text-[#d4a853] cursor-pointer"
                  >
                    Save
                  </button>
                </div>
              ) : (
                <div className="flex items-center gap-1 px-2 py-0.5 rounded bg-[#181214]/95 border border-[#7f1d1d] text-[11px] font-mono text-[#fca5a5] shadow">
                  <button
                    type="button"
                    onClick={() => {
                      setEditingEdgeId(edge.id);
                      setEdgeLabelDraft(edge.label || "");
                    }}
                    className="hover:text-[#f3efe6] cursor-pointer"
                    title="Click to edit hypothesis label"
                  >
                    {edge.label || "Link"}
                  </button>
                  <button
                    type="button"
                    onClick={() =>
                      commitBoard(
                        nodes,
                        edges.filter((ed) => ed.id !== edge.id)
                      )
                    }
                    className="text-[#a19e96] hover:text-[#f87171] cursor-pointer"
                    title="Remove link"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </div>
              )}
            </div>
          );
        })}

        {nodes.length === 0 && (
          <div className="absolute inset-0 flex flex-col items-center justify-center text-center p-6 pointer-events-none z-10">
            <Pin className="w-8 h-8 text-[#d4a853] mb-2 opacity-80" />
            <p className="font-display text-lg text-[#f3efe6]">Your Caseboard Is Empty</p>
            <p className="text-xs text-[#a19e96] max-w-sm mt-1">
              Click <strong className="text-[#d4a853]">Pin Clues & Suspects</strong>,{" "}
              <strong className="text-[#d4a853]">Add Note</strong>, or{" "}
              <strong className="text-[#d4a853]">Auto-Pin All</strong> above to map your case.
            </p>
          </div>
        )}

        {nodes.map((node) => {
          const isConnectingSource = connectingFromId === node.id;
          const suspectRef =
            node.type === "suspect" ? suspects.find((s) => s.id === node.refId) : null;

          return (
            <div
              key={node.id}
              onPointerDown={(e) => handleCardPointerDown(e, node)}
              style={{ left: node.x, top: node.y, width: CARD_WIDTH }}
              className={`absolute z-20 rounded-lg border shadow-xl transition-shadow cursor-grab active:cursor-grabbing ${
                node.type === "note"
                  ? "bg-[#241f14]/95 border-[#d4a853]/70"
                  : node.type === "suspect"
                  ? "bg-[#16181f]/95 border-[#3f4350]"
                  : "bg-[#14151a]/95 border-[#2f323d]"
              } ${isConnectingSource ? "ring-2 ring-[#d4a853]" : ""}`}
            >
              <div className="px-2.5 pt-1.5 pb-1 flex items-center justify-between border-b border-white/10">
                <div className="flex items-center gap-1 text-[10px] font-mono text-[#a19e96]">
                  <GripVertical className="w-3 h-3 text-[#716e66]" />
                  <span className="uppercase">{node.type}</span>
                </div>

                <span className="w-2.5 h-2.5 rounded-full bg-[#9f2b2b] border border-[#f87171] shadow" />

                <div className="flex items-center gap-1">
                  <button
                    type="button"
                    onClick={() => handleNodeConnectClick(node.id)}
                    className={`px-1.5 py-0.5 rounded text-[10px] font-mono cursor-pointer ${
                      isConnectingSource
                        ? "bg-[#d4a853] text-[#0b0c0e]"
                        : "bg-[#23252f] text-[#d4a853] hover:bg-[#2f323f]"
                    }`}
                    title="Draw connecting line"
                  >
                    {isConnectingSource ? "Source" : "Link"}
                  </button>
                  <button
                    type="button"
                    onClick={() => handleRemoveNode(node.id)}
                    className="text-[#a19e96] hover:text-[#f87171] cursor-pointer"
                    title="Unpin card"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </div>
              </div>

              <div className="p-2.5 space-y-1.5">
                {node.type === "suspect" && (
                  <div className="flex items-center gap-2">
                    <CharacterPortrait
                      suspectId={node.refId}
                      portraitSvg={suspectRef?.portraitSvg}
                      imageUrl={suspectRef?.imageUrl}
                      imageStatus={suspectRef?.imageStatus}
                      name={node.title}
                      size="xs"
                      stressLevel={suspectRef?.currentStress ?? null}
                    />
                    <div className="min-w-0">
                      <div className="font-display font-bold text-xs text-[#f3efe6] truncate">
                        {node.title}
                      </div>
                      <div className="text-[10px] text-[#d4a853] truncate">{node.subtitle}</div>
                    </div>
                  </div>
                )}

                {node.type === "clue" && (
                  <div>
                    <div className="font-display font-bold text-xs text-[#f3efe6] truncate">
                      {node.title}
                    </div>
                    <div className="text-[10px] font-mono text-[#d4a853]">{node.subtitle}</div>
                    <p className="text-[11px] text-[#a19e96] line-clamp-2 mt-1 leading-snug">
                      {node.body}
                    </p>
                  </div>
                )}

                {node.type === "note" && (
                  <div>
                    {editingNoteId === node.id ? (
                      <div className="space-y-1">
                        <textarea
                          rows={2}
                          value={noteTextDraft}
                          onChange={(e) => setNoteTextDraft(e.target.value)}
                          className="w-full p-1 rounded bg-[#0b0c0e] border border-[#d4a853] text-[11px] text-[#f3efe6] focus:outline-none"
                        />
                        <button
                          type="button"
                          onClick={() => handleSaveNoteText(node.id)}
                          className="text-[10px] font-mono text-[#d4a853] cursor-pointer"
                        >
                          Done
                        </button>
                      </div>
                    ) : (
                      <p
                        onClick={() => {
                          setEditingNoteId(node.id);
                          setNoteTextDraft(node.body);
                        }}
                        title="Click to edit note"
                        className="text-[11px] text-[#f3efe6] leading-snug cursor-text line-clamp-3"
                      >
                        {node.body}
                      </p>
                    )}
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Modal 1: Pin Clues & Suspects Window */}
      {activeBoardModal === "tray" && (
        <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-2xl max-h-[90dvh] flex flex-col bg-[#14151a] border border-[#2a2c34] rounded-xl overflow-hidden animate-noir-enter">
            <div className="px-5 py-3.5 border-b border-[#2a2c34] flex items-center justify-between">
              <h3 className="font-display text-lg font-bold text-[#f3efe6]">
                Pin Suspects & Evidence to Board
              </h3>
              <button
                onClick={() => setActiveBoardModal(null)}
                className="p-1.5 rounded-lg text-[#a19e96] hover:text-[#f3efe6] cursor-pointer"
                aria-label="Close pin tray"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <div className="p-5 overflow-y-auto grid grid-cols-1 md:grid-cols-2 gap-5">
              <div className="space-y-2">
                <div className="text-xs font-mono text-[#d4a853]">Suspects ({suspects.length})</div>
                <div className="space-y-2">
                  {suspects.map((s) => {
                    const pinned = isPinned("suspect", s.id);
                    return (
                      <div key={s.id} className="p-2.5 rounded-lg bg-[#111216] border border-[#2a2c34] flex items-center justify-between gap-2 text-xs">
                        <div className="flex items-center gap-2 min-w-0">
                          <CharacterPortrait suspectId={s.id} portraitSvg={s.portraitSvg} name={s.name} size="xs" />
                          <div className="min-w-0">
                            <div className="font-medium text-[#f3efe6] truncate">{s.name}</div>
                            <div className="text-[11px] text-[#a19e96] truncate">{s.role}</div>
                          </div>
                        </div>
                        <button
                          type="button"
                          disabled={pinned}
                          onClick={() => pinItem("suspect", s.id)}
                          className="px-2.5 py-1 rounded bg-[#23252f] hover:bg-[#d4a853] hover:text-[#0b0c0e] text-[#d4a853] text-[11px] font-medium cursor-pointer disabled:opacity-40 shrink-0"
                        >
                          {pinned ? "Pinned" : "Pin"}
                        </button>
                      </div>
                    );
                  })}
                </div>
              </div>

              <div className="space-y-2">
                <div className="text-xs font-mono text-[#d4a853]">Collected Clues ({discoveredClues.length})</div>
                {discoveredClues.length === 0 ? (
                  <p className="text-xs text-[#a19e96] p-3 rounded-lg bg-[#111216] border border-[#2a2c34]">
                    Inspect crime scene hotspots to collect evidence first.
                  </p>
                ) : (
                  <div className="space-y-2">
                    {discoveredClues.map((clue) => {
                      const pinned = isPinned("clue", clue.id);
                      return (
                        <div key={clue.id} className="p-2.5 rounded-lg bg-[#111216] border border-[#2a2c34] flex items-center justify-between gap-2 text-xs">
                          <div className="min-w-0">
                            <div className="font-medium text-[#f3efe6] truncate flex items-center gap-1.5">
                              <FileSearch className="w-3.5 h-3.5 text-[#d4a853] shrink-0" />
                              <span className="truncate">{clue.name}</span>
                            </div>
                            <div className="text-[11px] text-[#a19e96] truncate">{clue.category || "Forensic"}</div>
                          </div>
                          <button
                            type="button"
                            disabled={pinned}
                            onClick={() => pinItem("clue", clue.id)}
                            className="px-2.5 py-1 rounded bg-[#23252f] hover:bg-[#d4a853] hover:text-[#0b0c0e] text-[#d4a853] text-[11px] font-medium cursor-pointer disabled:opacity-40 shrink-0"
                          >
                            {pinned ? "Pinned" : "Pin"}
                          </button>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Modal 2: Quick Hypothesis Note Window */}
      {activeBoardModal === "note" && (
        <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-md max-h-[90dvh] overflow-y-auto bg-[#14151a] border border-[#2a2c34] rounded-xl p-6 space-y-4 animate-noir-enter">
            <div className="flex items-center justify-between border-b border-[#2a2c34] pb-3">
              <div className="flex items-center gap-2 text-[#d4a853]">
                <StickyNote className="w-4 h-4" />
                <h3 className="font-display text-lg font-bold text-[#f3efe6]">Pin Hypothesis Note</h3>
              </div>
              <button
                onClick={() => setActiveBoardModal(null)}
                className="p-1.5 rounded-lg text-[#a19e96] hover:text-[#f3efe6] cursor-pointer"
                aria-label="Close note modal"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <textarea
              rows={3}
              value={noteInput}
              onChange={(e) => setNoteInput(e.target.value)}
              placeholder="Write a hypothesis (e.g. Size 11 boot print matches arrival ledger at 10:22 PM)..."
              className="w-full p-3 rounded-lg bg-[#0b0c0e] border border-[#2a2c34] text-sm text-[#f3efe6] placeholder-[#716e66] focus:outline-none focus:border-[#d4a853]"
            />
            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setActiveBoardModal(null)}
                className="px-4 py-2 rounded-lg text-xs text-[#a19e96] hover:text-[#f3efe6] cursor-pointer"
              >
                Cancel
              </button>
              <button
                type="button"
                disabled={!noteInput.trim()}
                onClick={() => {
                  pinItem("note", noteInput);
                  setNoteInput("");
                  setActiveBoardModal(null);
                }}
                className="px-4 py-2 rounded-lg bg-[#d4a853] text-[#0b0c0e] text-xs font-semibold flex items-center gap-1.5 cursor-pointer disabled:opacity-40"
              >
                <Plus className="w-3.5 h-3.5" />
                <span>Pin to Board</span>
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default VisualCorkboard;
