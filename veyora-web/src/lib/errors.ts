import { ApiError } from "@/lib/api";
import type { Dict } from "@/lib/i18n";

/** The backend answers in English, so its error codes are mapped to the chosen language. */
export function errorText(t: Dict, error: unknown): string {
  const code = error instanceof ApiError ? error.code : "generic";
  return t.errors[code as keyof Dict["errors"]] ?? t.errors.generic;
}
