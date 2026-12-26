"use client";

import { useMemo, useSyncExternalStore } from "react";

/** Keeps the chosen offer and the confirmation for this browser tab only. */
export function save(key: string, value: unknown) {
  sessionStorage.setItem(key, JSON.stringify(value));
  window.dispatchEvent(new Event("veyora-session"));
}

function subscribe(onChange: () => void) {
  window.addEventListener("veyora-session", onChange);
  return () => window.removeEventListener("veyora-session", onChange);
}

/** undefined while rendering on the server, null when nothing is stored. */
export function useSessionValue<T>(key: string): T | null | undefined {
  const raw = useSyncExternalStore(subscribe, () => sessionStorage.getItem(key), () => undefined);
  return useMemo(() => (raw === undefined ? undefined : raw === null ? null : (JSON.parse(raw) as T)), [raw]);
}

export function forget(key: string) {
  sessionStorage.removeItem(key);
  window.dispatchEvent(new Event("veyora-session"));
}
