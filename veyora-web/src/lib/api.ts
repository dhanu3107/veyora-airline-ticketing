export const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000").replace(/\/$/, "");

export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
    public code: string,
    public fields: { field?: string; message?: string }[] = [],
  ) {
    super(message);
  }
}

/** fetch + JSON with the backend's error shape turned into an ApiError. */
export async function request<T>(url: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(url, { cache: "no-store", ...init });
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") throw error;
    throw new ApiError("We could not reach the booking service. Please try again in a moment.", 0, "network");
  }
  const body = await response.json().catch(() => null);
  if (!response.ok) {
    const err = body?.error;
    throw new ApiError(err?.message ?? "Something went wrong. Please try again.", response.status, err?.code ?? "unknown", err?.fields ?? []);
  }
  return body as T;
}

export const postJson = <T>(url: string, data: unknown) =>
  request<T>(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) });
