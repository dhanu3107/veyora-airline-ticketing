"use client";

import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { ApiError, postJson, request } from "@/lib/api";
import { makeFormatters } from "@/lib/format";
import type { AdminBooking, AdminSettings, BookingStatus } from "@/lib/types";

const { longDate, money } = makeFormatters("en");

const LABEL: Record<BookingStatus, string> = {
  PENDING_PAYMENT: "Awaiting payment",
  PAYMENT_VERIFIED: "Payment verified",
  TICKET_ISSUED: "PNR issued",
};

interface Data {
  bookings: AdminBooking[];
  total: number;
  settings: AdminSettings;
}

export function Dashboard() {
  const router = useRouter();
  const [data, setData] = useState<Data | null>(null);
  const [error, setError] = useState("");
  const [busyId, setBusyId] = useState<number | null>(null);
  const [filter, setFilter] = useState<BookingStatus | "ALL">("ALL");

  const fail = useCallback((e: unknown) => {
    if (e instanceof ApiError && e.status === 401) router.replace("/admin/login");
    else setError(e instanceof ApiError ? e.message : "Something went wrong.");
  }, [router]);

  const load = useCallback(() =>
    Promise.all([
      request<{ items: AdminBooking[]; total: number }>("/api/admin/bookings?limit=200"),
      request<AdminSettings>("/api/admin/settings"),
    ]).then(([list, settings]) => setData({ bookings: list.items, total: list.total, settings }), fail),
  [fail]);

  useEffect(() => { void load(); }, [load]);

  async function act(id: number, action: "verify-payment" | "issue") {
    setBusyId(id);
    setError("");
    try {
      await request(`/api/admin/bookings/${id}/${action}`, { method: "PATCH" });
    } catch (e) {
      fail(e);
    }
    await load();
    setBusyId(null);
  }

  async function signOut() {
    await postJson("/api/admin/logout", {}).catch(() => {});
    router.replace("/admin/login");
  }

  if (!data) {
    return (
      <div className="container-page py-10">
        {error ? <p role="alert" className="alert">{error}</p> : <p className="text-bark-600">Loading dashboard…</p>}
      </div>
    );
  }

  const count = (s: BookingStatus) => data.bookings.filter((b) => b.status === s).length;
  const rows = data.bookings.filter((b) => filter === "ALL" || b.status === filter);

  return (
    <div className="container-page py-8">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-bold text-espresso-900">Operations dashboard</h1>
        <div className="flex gap-2">
          <button type="button" className="btn-secondary" onClick={() => void load()}>Refresh</button>
          <button type="button" className="btn-secondary" onClick={signOut}>Sign out</button>
        </div>
      </div>
      {error && <p role="alert" className="alert mt-4">{error}</p>}

      <dl className="mt-6 grid grid-cols-2 gap-3 md:grid-cols-4">
        {[["All requests", data.total], [LABEL.PENDING_PAYMENT, count("PENDING_PAYMENT")],
          [LABEL.PAYMENT_VERIFIED, count("PAYMENT_VERIFIED")], [LABEL.TICKET_ISSUED, count("TICKET_ISSUED")]].map(([term, value]) => (
          <div key={term} className="card p-4">
            <dt className="text-xs font-semibold text-bark-600">{term}</dt>
            <dd className="mt-1 text-2xl font-bold text-espresso-900">{value}</dd>
          </div>
        ))}
      </dl>

      <section className="card mt-6" aria-labelledby="requests-heading">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-sand-200 p-4">
          <h2 id="requests-heading" className="font-semibold text-espresso-900">Booking requests</h2>
          <label className="flex items-center gap-2 text-sm">
            <span className="text-bark-600">Status</span>
            <select className="field w-auto" value={filter} onChange={(e) => setFilter(e.target.value as BookingStatus | "ALL")}>
              <option value="ALL">All</option>
              {Object.entries(LABEL).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
            </select>
          </label>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[64rem] text-left text-sm">
            <thead className="bg-latte-100/60 text-xs text-bark-600">
              <tr>{["Reference", "Passenger", "Flight", "Wholesale", "Net margin", "Customer price", "Status", "Action"].map((h) => <th key={h} scope="col" className="px-4 py-3 font-semibold">{h}</th>)}</tr>
            </thead>
            <tbody>
              {rows.map((b) => (
                <tr key={b.id} className="border-t border-sand-200 align-top">
                  <th scope="row" className="px-4 py-3 font-semibold text-espresso-900">{b.reference_code}</th>
                  <td className="px-4 py-3">{b.customer_name}<br /><span className="text-xs text-bark-600">{b.email}<br />{b.whatsapp}</span></td>
                  <td className="px-4 py-3">{b.airline} · {b.route}<br /><span className="text-xs text-bark-600">{b.departure_date.split(" / ").map(longDate).join(" / ")}<br />{b.baggage}</span></td>
                  <td className="px-4 py-3 tabular-nums">{money(b.base_price, b.currency)}</td>
                  <td className="px-4 py-3 font-semibold tabular-nums">{money(b.final_price - b.base_price, b.currency)}</td>
                  <td className="px-4 py-3 tabular-nums">{money(b.final_price, b.currency)}</td>
                  <td className="px-4 py-3"><span className="tag">{LABEL[b.status]}</span></td>
                  <td className="px-4 py-3">
                    {b.status === "PENDING_PAYMENT" && (
                      <button type="button" className="btn-secondary" disabled={busyId !== null} onClick={() => act(b.id, "verify-payment")}>Verify payment</button>
                    )}
                    {b.status === "PAYMENT_VERIFIED" && (
                      <button type="button" className="btn-primary" disabled={busyId !== null} onClick={() => act(b.id, "issue")}>Issue PNR</button>
                    )}
                    {b.status === "TICKET_ISSUED" && <span className="font-mono font-semibold tracking-wider">{b.pnr_code}</span>}
                  </td>
                </tr>
              ))}
              {rows.length === 0 && <tr><td colSpan={8} className="px-4 py-6 text-bark-600">No requests with this status.</td></tr>}
            </tbody>
          </table>
        </div>
      </section>

      <SettingsPanel key={JSON.stringify(data.settings)} settings={data.settings} onSaved={load} onError={fail} />
    </div>
  );
}

function SettingsPanel({ settings, onSaved, onError }: { settings: AdminSettings; onSaved: () => Promise<void>; onError: (e: unknown) => void }) {
  const [type, setType] = useState(settings.markup_type);
  const [value, setValue] = useState(String(settings.markup_value));
  const [mode, setMode] = useState(settings.data_mode);
  const [saving, setSaving] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    try {
      await request("/api/admin/settings", {
        method: "PUT",
        body: JSON.stringify({ markup_type: type, markup_value: Number(value), data_mode: mode }),
      });
      await onSaved();
    } catch (err) {
      onError(err);
    }
    setSaving(false);
  }

  return (
    <section className="card mt-6 p-4" aria-labelledby="settings-heading">
      <h2 id="settings-heading" className="font-semibold text-espresso-900">Pricing and data source</h2>
      <p className="text-sm text-bark-600">Changes apply to new searches.</p>
      <form onSubmit={submit} className="mt-4 grid gap-3 sm:grid-cols-4 sm:items-end">
        <label>
          <span className="label">Markup type</span>
          <select className="field" value={type} onChange={(e) => setType(e.target.value as AdminSettings["markup_type"])}>
            <option value="flat">Fixed amount (EUR)</option>
            <option value="percent">Percentage</option>
          </select>
        </label>
        <label>
          <span className="label">{type === "flat" ? "Amount in EUR (max 500)" : "Percent (max 100)"}</span>
          <input className="field" type="number" min={0} max={type === "flat" ? 500 : 100} step="0.01" required value={value} onChange={(e) => setValue(e.target.value)} />
        </label>
        <label>
          <span className="label">Flight data</span>
          <select className="field" value={mode} onChange={(e) => setMode(e.target.value as AdminSettings["data_mode"])}>
            <option value="DEMO_PORTFOLIO">Sample fares</option>
            <option value="DUFFEL_SANDBOX" disabled={!settings.duffel_configured}>
              Duffel test environment{settings.duffel_configured ? "" : " (no test key)"}
            </option>
          </select>
        </label>
        <button type="submit" className="btn-primary" disabled={saving}>{saving ? "Saving…" : "Save settings"}</button>
      </form>
    </section>
  );
}
