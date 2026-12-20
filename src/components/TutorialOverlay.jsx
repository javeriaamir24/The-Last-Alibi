import React from "react";
import { X, Search, MessageSquare, FolderKanban, Gavel } from "lucide-react";

export function TutorialOverlay({ onClose }) {
  const steps = [
    {
      icon: <Search className="w-4 h-4 text-[#d4a853]" />,
      title: "1. Search Crime Scenes",
      text: "Use the location bar above the room to move between five areas. Click gold markers to inspect and collect physical clues.",
    },
    {
      icon: <MessageSquare className="w-4 h-4 text-[#d4a853]" />,
      title: "2. Interrogate & Present Clues",
      text: "Open the Interrogation Room or click a suspect in a room. Ask anything in plain English, and present clues to catch them in contradictions.",
    },
    {
      icon: <FolderKanban className="w-4 h-4 text-[#d4a853]" />,
      title: "3. Evidence Board & Forensics",
      text: "Inspect collected clues, ask the forensic laboratory for leads, draw connection links between clues and suspects, and log theories in your Journal.",
    },
    {
      icon: <Gavel className="w-4 h-4 text-[#d4a853]" />,
      title: "4. Deliver Your Indictment",
      text: "When ready, click Accuse Suspect to pick the murderer, motive, and smoking gun, audit your brief, and unlock the full morning report.",
    },
  ];

  return (
    <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="w-full max-w-2xl max-h-[90dvh] overflow-y-auto bg-[#14151a] border border-[#2a2c34] rounded-xl p-5 sm:p-6 space-y-5 animate-noir-enter">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="font-display text-xl font-bold text-[#f3efe6]">Detective Field Guide</h2>
            <p className="text-xs text-[#a19e96] mt-0.5">Four steps to crack the case before dawn</p>
          </div>
          <button
            onClick={onClose}
            className="p-2 rounded-lg text-[#a19e96] hover:text-[#f3efe6] hover:bg-[#1e2026] cursor-pointer"
            aria-label="Close guide"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          {steps.map((st, idx) => (
            <div key={idx} className="p-4 rounded-lg bg-[#111216] border border-[#2a2c34] space-y-1.5">
              <div className="flex items-center gap-2 text-sm font-semibold text-[#f3efe6]">
                {st.icon}
                <span>{st.title}</span>
              </div>
              <p className="text-xs text-[#a19e96] leading-relaxed">{st.text}</p>
            </div>
          ))}
        </div>

        <div className="flex justify-end pt-2 border-t border-[#2a2c34]">
          <button
            onClick={onClose}
            className="px-5 py-2 rounded-lg bg-[#d4a853] hover:bg-[#e0b866] text-[#0b0c0e] text-sm font-semibold cursor-pointer"
          >
            Resume Investigation
          </button>
        </div>
      </div>
    </div>
  );
}

export default TutorialOverlay;
