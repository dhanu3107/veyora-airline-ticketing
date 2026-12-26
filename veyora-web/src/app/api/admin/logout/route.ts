import { cookies } from "next/headers";
import { ADMIN_COOKIE, errorResponse, sameOrigin } from "@/lib/server";

export async function POST(request: Request) {
  if (!sameOrigin(request)) return errorResponse(403, "forbidden", "Cross-site request refused.");
  (await cookies()).set(ADMIN_COOKIE, "", { path: "/api/admin", maxAge: 0 });
  return Response.json({ ok: true });
}
