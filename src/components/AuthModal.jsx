import React, { useState } from "react";
import { X, Shield, LogIn, UserPlus, Loader2 } from "lucide-react";
import { api } from "../api";

const AVATAR_OPTIONS = [
  { id: "detective_1", label: "Classic Noir" },
  { id: "detective_2", label: "Night Watch" },
  { id: "detective_3", label: "Forensic Ace" },
  { id: "inspector", label: "Chief Inspector" },
  { id: "noir_fedora", label: "Shadow Sleuth" },
];

export function AuthModal({ initialMode = "login", onClose, onAuthenticated }) {
  const [mode, setMode] = useState(initialMode); // "login" | "register"
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [identifier, setIdentifier] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [avatar, setAvatar] = useState("detective_1");
  const [error, setError] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setIsSubmitting(true);
    try {
      if (mode === "register") {
        if (password !== confirmPassword) {
          setError("Password and confirm password do not match.");
          setIsSubmitting(false);
          return;
        }
        const res = await api.register({
          username,
          email,
          password,
          confirm_password: confirmPassword,
          avatar,
        });
        onAuthenticated?.(res);
        onClose?.();
      } else {
        const res = await api.login({ identifier, password });
        onAuthenticated?.(res);
        onClose?.();
      }
    } catch (err) {
      setError(err?.message || "Authentication failed.");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="w-full max-w-md bg-[#14151a] border border-[#2a2c34] rounded-xl overflow-hidden shadow-2xl animate-noir-enter">
        <div className="px-6 py-4 border-b border-[#2a2c34] flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Shield className="w-5 h-5 text-[#d4a853]" />
            <h3 className="font-display text-xl font-bold text-[#f3efe6]">
              Detective Bureau Credentials
            </h3>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-[#a19e96] hover:text-[#f3efe6] hover:bg-[#1e2026] cursor-pointer"
            aria-label="Close"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="px-6 pt-4 flex gap-2">
          <button
            type="button"
            onClick={() => { setMode("login"); setError(null); }}
            className={`flex-1 py-2 rounded-lg text-xs font-semibold flex items-center justify-center gap-1.5 border cursor-pointer ${
              mode === "login"
                ? "bg-[#d4a853] text-[#0b0c0e] border-[#d4a853]"
                : "bg-[#0b0c0e] text-[#a19e96] border-[#2a2c34]"
            }`}
          >
            <LogIn className="w-3.5 h-3.5" /> Login
          </button>
          <button
            type="button"
            onClick={() => { setMode("register"); setError(null); }}
            className={`flex-1 py-2 rounded-lg text-xs font-semibold flex items-center justify-center gap-1.5 border cursor-pointer ${
              mode === "register"
                ? "bg-[#d4a853] text-[#0b0c0e] border-[#d4a853]"
                : "bg-[#0b0c0e] text-[#a19e96] border-[#2a2c34]"
            }`}
          >
            <UserPlus className="w-3.5 h-3.5" /> Register
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-6 space-y-3.5">
          {error && (
            <div className="px-3 py-2 rounded-lg bg-[#9f2b2b]/20 border border-[#9f2b2b] text-xs text-[#fca5a5]">
              {error}
            </div>
          )}

          {mode === "login" ? (
            <>
              <div>
                <label className="block text-[11px] font-mono text-[#a19e96] mb-1">Username or Email</label>
                <input
                  type="text"
                  required
                  value={identifier}
                  onChange={(e) => setIdentifier(e.target.value)}
                  placeholder="detective@bureau.org"
                  className="w-full px-3 py-2 rounded-lg bg-[#0b0c0e] border border-[#2a2c34] text-sm text-[#f3efe6] focus:outline-none focus:border-[#d4a853]"
                />
              </div>
              <div>
                <label className="block text-[11px] font-mono text-[#a19e96] mb-1">Password</label>
                <input
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full px-3 py-2 rounded-lg bg-[#0b0c0e] border border-[#2a2c34] text-sm text-[#f3efe6] focus:outline-none focus:border-[#d4a853]"
                />
              </div>
            </>
          ) : (
            <>
              <div>
                <label className="block text-[11px] font-mono text-[#a19e96] mb-1">Username</label>
                <input
                  type="text"
                  required
                  minLength={3}
                  maxLength={24}
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  placeholder="InspectorVance"
                  className="w-full px-3 py-2 rounded-lg bg-[#0b0c0e] border border-[#2a2c34] text-sm text-[#f3efe6] focus:outline-none focus:border-[#d4a853]"
                />
              </div>
              <div>
                <label className="block text-[11px] font-mono text-[#a19e96] mb-1">Email</label>
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="inspector@bureau.org"
                  className="w-full px-3 py-2 rounded-lg bg-[#0b0c0e] border border-[#2a2c34] text-sm text-[#f3efe6] focus:outline-none focus:border-[#d4a853]"
                />
              </div>
              <div className="grid grid-cols-2 gap-2.5">
                <div>
                  <label className="block text-[11px] font-mono text-[#a19e96] mb-1">Password</label>
                  <input
                    type="password"
                    required
                    minLength={8}
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="Min 8 chars"
                    className="w-full px-3 py-2 rounded-lg bg-[#0b0c0e] border border-[#2a2c34] text-sm text-[#f3efe6] focus:outline-none focus:border-[#d4a853]"
                  />
                </div>
                <div>
                  <label className="block text-[11px] font-mono text-[#a19e96] mb-1">Confirm</label>
                  <input
                    type="password"
                    required
                    minLength={8}
                    value={confirmPassword}
                    onChange={(e) => setConfirmPassword(e.target.value)}
                    placeholder="Repeat password"
                    className="w-full px-3 py-2 rounded-lg bg-[#0b0c0e] border border-[#2a2c34] text-sm text-[#f3efe6] focus:outline-none focus:border-[#d4a853]"
                  />
                </div>
              </div>
              <div>
                <label className="block text-[11px] font-mono text-[#a19e96] mb-1">Badge Avatar</label>
                <select
                  value={avatar}
                  onChange={(e) => setAvatar(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg bg-[#0b0c0e] border border-[#2a2c34] text-sm text-[#f3efe6] focus:outline-none focus:border-[#d4a853]"
                >
                  {AVATAR_OPTIONS.map((a) => (
                    <option key={a.id} value={a.id}>{a.label}</option>
                  ))}
                </select>
              </div>
            </>
          )}

          <button
            type="submit"
            disabled={isSubmitting}
            className="w-full py-2.5 rounded-lg bg-[#9f2b2b] hover:bg-[#b83333] text-[#f3efe6] text-sm font-semibold flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50"
          >
            {isSubmitting && <Loader2 className="w-4 h-4 animate-spin" />}
            <span>{mode === "login" ? "Sign In to Bureau" : "Create Detective Account"}</span>
          </button>
        </form>
      </div>
    </div>
  );
}

export default AuthModal;
