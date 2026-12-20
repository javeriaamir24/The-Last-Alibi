import React from "react";

export function Header({
  activeTab = "scene",
  onSelectTab,
  onGoHome,
  onOpenAccusation,
  onOpenHelp,
  onOpenAuth,
  onOpenHub,
  currentUser = null,
  discoveredCluesCount = 0,
  totalCluesCount = 7,
}) {
  const navItems = [
    { id: "scene", label: "Crime Scene" },
    { id: "interrogate", label: "Interrogation" },
    { id: "board", label: `Evidence Board (${discoveredCluesCount}/${totalCluesCount})` },
    { id: "suspects", label: "Suspects" },
    { id: "help", label: "How to Play" },
  ];

  return (
    <header className="w-full shrink-0 bg-[#0b0c0e]/95 backdrop-blur-md border-b border-[#2a2c34] z-40">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 h-14 flex items-center justify-between gap-4">
        <button
          onClick={onGoHome}
          className="font-display text-lg font-bold tracking-wide text-[#f3efe6] hover:text-[#d4a853] transition-colors whitespace-nowrap shrink-0 cursor-pointer"
        >
          The Last Alibi
        </button>

        <nav className="hidden md:flex items-center gap-5 text-sm">
          {navItems.map((item) => {
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => (item.id === "help" ? onOpenHelp() : onSelectTab(item.id))}
                className={`whitespace-nowrap shrink-0 pb-0.5 transition-colors cursor-pointer ${
                  isActive
                    ? "text-[#d4a853] border-b border-[#d4a853] font-medium"
                    : "text-[#a19e96] hover:text-[#f3efe6]"
                }`}
              >
                {item.label}
              </button>
            );
          })}
        </nav>

        <div className="flex items-center gap-2 shrink-0">
          {onOpenHub && (
            <button
              onClick={() => onOpenHub("leaderboard")}
              className="hidden sm:inline-flex px-2.5 py-1.5 rounded-lg bg-[#17181d] hover:bg-[#22242c] border border-[#2a2c34] text-xs text-[#d4a853] cursor-pointer whitespace-nowrap"
            >
              Leaderboard
            </button>
          )}
          {currentUser ? (
            <button
              onClick={() => onOpenHub?.("dashboard")}
              className="px-2.5 py-1.5 rounded-lg bg-[#17181d] hover:bg-[#22242c] border border-[#d4a853]/50 text-xs text-[#f3efe6] cursor-pointer whitespace-nowrap"
            >
              {currentUser.username}
            </button>
          ) : (
            onOpenAuth && (
              <button
                onClick={() => onOpenAuth("login")}
                className="px-2.5 py-1.5 rounded-lg bg-[#17181d] hover:bg-[#22242c] border border-[#2a2c34] text-xs text-[#c7c2b6] hover:text-[#f3efe6] cursor-pointer whitespace-nowrap"
              >
                Sign In
              </button>
            )
          )}
          <button
            onClick={onOpenAccusation}
            className="px-3.5 py-1.5 rounded-lg bg-[#9f2b2b] hover:bg-[#b83333] text-[#f3efe6] text-xs sm:text-sm font-semibold transition-colors whitespace-nowrap shrink-0 cursor-pointer"
          >
            Accuse
          </button>
        </div>
      </div>
    </header>
  );
}

export default Header;
