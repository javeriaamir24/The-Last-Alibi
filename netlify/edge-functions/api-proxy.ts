// Proxies /api/* to the Flask backend (FLASK_BACKEND_URL), mirroring server.ts,
// so auth/CSRF cookies stay first-party on the Netlify domain.
const FORWARD_HEADERS = [
  "content-type",
  "accept",
  "authorization",
  "cookie",
  "x-session-id",
  "x-case-id",
  "x-admin-key",
  "x-csrf-token",
];

export default async (req: Request) => {
  let backend = (Netlify.env.get("FLASK_BACKEND_URL") || "").trim().replace(/\/+$/, "").replace(/\/api$/, "");
  if (backend && !/^https?:\/\//.test(backend)) backend = `https://${backend}`;
  const reachable = /^https?:\/\//.test(backend) && !/\/\/(localhost|127\.0\.0\.1|0\.0\.0\.0)(:|\/|$)/.test(backend);

  if (!reachable) {
    return Response.json(
      { error: "The case archives are temporarily unavailable. Please try again in a moment." },
      { status: 503 },
    );
  }

  const url = new URL(req.url);
  const target = `${backend}${url.pathname}${url.search}`;

  const headers = new Headers();
  for (const name of FORWARD_HEADERS) {
    const value = req.headers.get(name);
    if (value) headers.set(name, value);
  }
  headers.set("x-forwarded-proto", url.protocol.replace(":", ""));
  const clientIp = req.headers.get("x-nf-client-connection-ip");
  if (clientIp) headers.set("x-forwarded-for", clientIp);

  try {
    const upstream = await fetch(target, {
      method: req.method,
      headers,
      body: ["GET", "HEAD"].includes(req.method) ? undefined : await req.arrayBuffer(),
      redirect: "manual",
    });

    const out = new Headers(upstream.headers);
    out.delete("content-encoding");
    out.delete("content-length");
    out.delete("transfer-encoding");
    return new Response(upstream.body, { status: upstream.status, headers: out });
  } catch (err) {
    console.error("Flask proxy error:", err instanceof Error ? err.message : "unknown");
    return Response.json(
      { error: "The case archives are temporarily unavailable. Please try again in a moment." },
      { status: 503 },
    );
  }
};

export const config = {
  path: "/api/*",
};
