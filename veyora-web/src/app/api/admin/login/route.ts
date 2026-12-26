import { cookies } from "next/headers";
import { ADMIN_COOKIE, BACKEND_URL, errorResponse, sameOrigin } from "@/lib/server";

export async function POST(request: Request) {
  if (!sameOrigin(request)) return errorResponse(403, "forbidden", "Cross-site request refused.");
  const body = await request.json().catch(() => null);
  if (typeof body?.username !== "string" || typeof body?.password !== "string") {
    return errorResponse(422, "validation_error", "Enter a username and password.");
  }
  let upstream: Response;
  try {
    upstream = await fetch(`${BACKEND_URL}/api/v1/admin/login`, {
      method: "POST",
      body: new URLSearchParams({ username: body.username, password: body.password }),
      cache: "no-store",
    });
  } catch {
    return errorResponse(502, "network", "The booking service is not reachable.");
  }
  const data = await upstream.json().catch(() => null);
  if (!upstream.ok) return Response.json(data ?? {}, { status: upstream.status });

  (await cookies()).set(ADMIN_COOKIE, data.access_token, {
    httpOnly: true,
    sameSite: "strict",
    secure: process.env.NODE_ENV === "production",
    path: "/api/admin",
    maxAge: data.expires_in,
  });
  return Response.json({ ok: true }); // the token is never exposed to page scripts
}
