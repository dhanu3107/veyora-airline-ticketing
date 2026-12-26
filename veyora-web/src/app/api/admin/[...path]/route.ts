import { cookies } from "next/headers";
import { ADMIN_COOKIE, BACKEND_URL, errorResponse, sameOrigin } from "@/lib/server";

// Only these backend admin endpoints can be reached through the proxy.
const ALLOWED: Record<string, RegExp> = {
  GET: /^(bookings|settings)$/,
  PUT: /^settings$/,
  PATCH: /^bookings\/\d+\/(verify-payment|issue)$/,
};

async function proxy(request: Request, context: RouteContext<"/api/admin/[...path]">) {
  const path = (await context.params).path.join("/");
  if (!ALLOWED[request.method]?.test(path)) return errorResponse(404, "not_found", "Not found.");
  if (request.method !== "GET" && !sameOrigin(request)) return errorResponse(403, "forbidden", "Cross-site request refused.");

  const token = (await cookies()).get(ADMIN_COOKIE)?.value;
  if (!token) return errorResponse(401, "unauthorized", "Please sign in.");

  try {
    const upstream = await fetch(`${BACKEND_URL}/api/v1/admin/${path}${new URL(request.url).search}`, {
      method: request.method,
      headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
      body: request.method === "PUT" ? await request.text() : undefined,
      cache: "no-store",
    });
    return new Response(await upstream.text(), {
      status: upstream.status,
      headers: { "Content-Type": "application/json", "Cache-Control": "no-store" },
    });
  } catch {
    return errorResponse(502, "network", "The booking service is not reachable.");
  }
}

export { proxy as GET, proxy as PUT, proxy as PATCH };
