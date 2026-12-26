"use client";

import { useState } from "react";
import { useI18n } from "@/components/LanguageProvider";
import { StatusSteps } from "@/components/StatusSteps";
import { API_URL, postJson } from "@/lib/api";
import { errorText } from "@/lib/errors";
import type { TrackResult } from "@/lib/types";

export function TrackForm({ initialRef }: { initialRef: string }) {
  const [reference, setReference] = useState(initialRef);
  const [surname, setSurname] = useState("");
  const [result, setResult] = useState<TrackResult | null>(null);
  const { t, city, longDate } = useI18n();
  const [error, setError] = useState<unknown>(null);
  const [busy, setBusy] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    const code = reference.trim().toUpperCase();
    setError(null);
    setResult(null);
    if (!/^VYT-\d{4,10}$/.test(code)) return setError("format");
    setBusy(true);
    try {
      setResult(await postJson<TrackResult>(`${API_URL}/api/v1/bookings/track`, {
        reference_code: code, last_name: surname.trim() || null,
      }));
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  }

  const [origin, destination] = result?.route.split("-") ?? [];

  return (
    <div className="container-page max-w-2xl py-10">
      <h1 className="text-2xl font-bold text-espresso-900">{t.track.title}</h1>
      <p className="mt-2 text-bark-600">{t.track.intro}</p>
      <form onSubmit={submit} noValidate className="card mt-6 grid gap-4 p-5 sm:grid-cols-[1fr_1fr_auto] sm:items-end">
        <label>
          <span className="label">{t.track.reference}</span>
          <input className="field uppercase" placeholder="VYT-1234" value={reference} onChange={(e) => setReference(e.target.value)} />
        </label>
        <label>
          <span className="label">{t.track.surname}</span>
          <input className="field" autoComplete="family-name" value={surname} onChange={(e) => setSurname(e.target.value)} />
        </label>
        <button type="submit" className="btn-primary" disabled={busy}>{busy ? t.track.checking : t.track.check}</button>
      </form>
      {error !== null && <p role="alert" className="alert mt-4">{error === "format" ? t.track.errRef : errorText(t, error)}</p>}
      <div aria-live="polite">
        {result && (
          <section className="card mt-4 p-5">
            <h2 className="font-semibold text-espresso-900">{result.reference_code}</h2>
            <p className="text-sm text-bark-600">{t.routes.title(city(origin), city(destination))} · {longDate(result.departure_date)} · {result.airline}</p>
            <p className="mt-2"><span className="tag">{result.baggage}</span></p>
            <StatusSteps status={result.status} />
            {result.pnr_code && (
              <div className="mt-5 rounded-lg border border-sand-200 bg-latte-100/60 p-4">
                <p className="text-xs font-semibold text-bark-600">{t.track.pnr}</p>
                <p className="mt-1 font-mono text-2xl font-bold tracking-widest text-espresso-900">{result.pnr_code}</p>
              </div>
            )}
            {result.status === "TICKET_ISSUED" && !result.pnr_code && (
              <p className="mt-4 text-sm text-bark-600">
                {result.name_matched === false ? t.track.mismatch : t.track.addSurname}
              </p>
            )}
          </section>
        )}
      </div>
    </div>
  );
}
