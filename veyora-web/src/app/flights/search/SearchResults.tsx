"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";
import { FlightCard } from "@/components/FlightCard";
import { useI18n } from "@/components/LanguageProvider";
import { SearchForm } from "@/components/SearchForm";
import { API_URL, ApiError, request } from "@/lib/api";
import { clockTime } from "@/lib/format";
import { errorText } from "@/lib/errors";
import { forget, save } from "@/lib/session";
import type { FlightOffer, SearchResponse } from "@/lib/types";

type Sort = "price" | "duration" | "departure";
type State = { key: string; data?: SearchResponse; error?: ApiError };

export function SearchResults() {
  const params = useSearchParams();
  // A new search (different URL) starts again at the outbound step.
  return <Search key={params.toString()} />;
}

function Search() {
  const router = useRouter();
  const params = useSearchParams();
  const { t, city, longDate, money } = useI18n();
  const origin = params.get("origin") ?? "";
  const destination = params.get("destination") ?? "";
  const date = params.get("date") ?? "";
  const returnDate = params.get("return") ?? "";
  const bags = params.get("bags") === "1";
  const adults = Math.min(6, Math.max(1, Number(params.get("adults")) || 1));

  const [outbound, setOutbound] = useState<FlightOffer | null>(null);
  const [attempt, setAttempt] = useState(0);
  const [state, setState] = useState<State>({ key: "" });
  const leg = outbound
    ? { origin: destination, destination: origin, departure_date: returnDate }
    : { origin, destination, departure_date: date };
  const query = new URLSearchParams({ ...leg, adults: String(adults) }).toString();
  const key = `${query}#${attempt}`;

  useEffect(() => {
    const controller = new AbortController();
    request<SearchResponse>(`${API_URL}/api/v1/flights/search?${query}`, { signal: controller.signal })
      .then((data) => setState({ key, data }))
      .catch((e: unknown) => {
        if (!controller.signal.aborted) setState({ key, error: e instanceof ApiError ? e : new ApiError("", 0, "generic") });
      });
    return () => controller.abort();
  }, [query, key]);

  const loading = state.key !== key;

  function checkout(out: FlightOffer, back?: FlightOffer) {
    const id = back ? `${out.offer_id}~${back.offer_id}` : out.offer_id;
    forget(`confirmation:${id}`); // demo offer ids repeat across dates
    save(`offer:${id}`, { offer: out, returnOffer: back, adults, date, returnDate, searchUrl: `/flights/search?${params.toString()}` });
    router.push(`/checkout/${encodeURIComponent(id)}`);
  }

  function select(offer: FlightOffer) {
    if (!returnDate) return checkout(offer);
    if (outbound) return checkout(outbound, offer);
    setOutbound(offer);
    window.scrollTo(0, 0);
  }

  // A return flight must leave after the outbound one has landed.
  const offers = (state.data?.offers ?? []).filter((o) => !outbound || o.depart_time > outbound.arrive_time);

  return (
    <>
      <div className="hero-bg py-5">
        <div className="container-page">
          <SearchForm initial={{ origin, destination, date, returnDate, round: !!returnDate, bags, adults }} />
        </div>
      </div>
      <div className="container-page py-6">
        <h1 className="text-xl font-bold text-espresso-900">{t.routes.title(city(leg.origin), city(leg.destination))}</h1>
        {leg.departure_date && <p className="text-sm text-bark-600">{longDate(leg.departure_date)} · {t.search.adults(adults)}</p>}
        {returnDate && <p className="mt-2 text-sm font-semibold text-espresso-900">{outbound ? t.results.chooseReturn : t.results.chooseOutbound}</p>}
        {outbound && (
          <div className="card mt-3 flex flex-wrap items-center justify-between gap-3 px-4 py-3 text-sm">
            <p>
              <span className="font-semibold text-espresso-900">{t.results.selected}:</span> {outbound.airline} {outbound.flight_numbers.join(" · ")} ·{" "}
              {longDate(date)} {clockTime(outbound.depart_time)} · {money(outbound.final_price, outbound.currency)}
            </p>
            <button type="button" className="font-semibold text-espresso-900 underline underline-offset-4" onClick={() => setOutbound(null)}>{t.results.change}</button>
          </div>
        )}

        {loading ? (
          <div className="mt-5 space-y-4" role="status" aria-label={t.results.searching}>
            {[0, 1, 2].map((i) => <div key={i} className="card h-48 animate-pulse bg-latte-100 motion-reduce:animate-none" />)}
          </div>
        ) : state.error ? (
          <div className="mt-5">
            <p role="alert" className="alert">{state.error.status === 422 ? t.results.invalid : errorText(t, state.error)}</p>
            <button type="button" className="btn-secondary mt-3" onClick={() => setAttempt((n) => n + 1)}>{t.results.retry}</button>
          </div>
        ) : (
          <Results key={state.key} offers={offers} mode={state.data?.data_mode} adults={adults} bags={bags} onSelect={select} />
        )}
      </div>
    </>
  );
}

function Results({ offers, mode, adults, bags, onSelect }: {
  offers: FlightOffer[];
  mode?: SearchResponse["data_mode"];
  adults: number;
  bags: boolean;
  onSelect: (o: FlightOffer) => void;
}) {
  const { t } = useI18n();
  const [stops, setStops] = useState<number[]>([]);
  const [airlines, setAirlines] = useState<string[]>([]);
  const [heavyBags, setHeavyBags] = useState(bags);
  const [sort, setSort] = useState<Sort>("price");
  const [open, setOpen] = useState(false);

  if (offers.length === 0) {
    return (
      <div className="card mt-5 p-8 text-center">
        <h2 className="font-semibold text-espresso-900">{t.results.noneTitle}</h2>
        <p className="mt-2 text-sm text-bark-600">{mode === "DEMO_PORTFOLIO" ? t.results.noneDemo : t.results.noneOther}</p>
      </div>
    );
  }

  const stopOptions = [...new Set(offers.map((o) => o.stops))].sort();
  const airlineOptions = [...new Set(offers.map((o) => o.airline))].sort();
  const toggle = <T,>(list: T[], item: T) => (list.includes(item) ? list.filter((x) => x !== item) : [...list, item]);

  const visible = offers
    .filter((o) => (stops.length === 0 || stops.includes(o.stops))
      && (airlines.length === 0 || airlines.includes(o.airline))
      && (!heavyBags || (o.checked_kg ?? 0) >= 35))
    .sort((a, b) => sort === "price" ? a.final_price - b.final_price
      : sort === "duration" ? a.duration_minutes - b.duration_minutes
      : a.depart_time.localeCompare(b.depart_time));

  const clear = () => { setStops([]); setAirlines([]); setHeavyBags(false); };
  const check = "size-4 accent-espresso-900";

  return (
    <div className="mt-5 grid gap-5 lg:grid-cols-[15rem_1fr] lg:items-start">
      <button type="button" className="btn-secondary lg:hidden" aria-expanded={open} onClick={() => setOpen(!open)}>
        {open ? t.results.hideFilters : t.results.showFilters}
      </button>
      <aside aria-label={t.results.filters} className={`card space-y-5 p-4 ${open ? "" : "hidden lg:block"}`}>
        <fieldset>
          <legend className="label">{t.results.stops}</legend>
          {stopOptions.map((n) => (
            <label key={n} className="flex items-center gap-2 py-1 text-sm">
              <input type="checkbox" className={check} checked={stops.includes(n)} onChange={() => setStops(toggle(stops, n))} />
              {n === 0 ? t.flight.direct : t.flight.stops(n)}
            </label>
          ))}
        </fieldset>
        <fieldset>
          <legend className="label">{t.results.baggage}</legend>
          <label className="flex items-center gap-2 py-1 text-sm">
            <input type="checkbox" className={check} checked={heavyBags} onChange={(e) => setHeavyBags(e.target.checked)} />
            {t.results.heavy}
          </label>
        </fieldset>
        <fieldset>
          <legend className="label">{t.results.airlines}</legend>
          {airlineOptions.map((name) => (
            <label key={name} className="flex items-center gap-2 py-1 text-sm">
              <input type="checkbox" className={check} checked={airlines.includes(name)} onChange={() => setAirlines(toggle(airlines, name))} />
              {name}
            </label>
          ))}
        </fieldset>
        <button type="button" className="text-sm font-medium text-espresso-900 underline underline-offset-4" onClick={clear}>{t.results.clear}</button>
      </aside>

      <section aria-label={t.titles.results}>
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <p className="text-sm text-bark-600" aria-live="polite">{t.results.count(visible.length, offers.length)}</p>
          <label className="flex items-center gap-2 text-sm">
            <span className="text-bark-600">{t.results.sort}</span>
            <select className="field w-auto" value={sort} onChange={(e) => setSort(e.target.value as Sort)}>
              <option value="price">{t.results.price}</option>
              <option value="duration">{t.results.duration}</option>
              <option value="departure">{t.results.departure}</option>
            </select>
          </label>
        </div>
        <div className="space-y-4">
          {visible.map((o) => <FlightCard key={o.offer_id} offer={o} adults={adults} onSelect={() => onSelect(o)} />)}
          {visible.length === 0 && <p className="card p-6 text-sm text-bark-600">{t.results.noMatch}</p>}
        </div>
      </section>
    </div>
  );
}
