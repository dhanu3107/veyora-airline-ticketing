"use client";

import { ArrowLeftRight, Luggage, Search } from "lucide-react";
import { useRouter } from "next/navigation";
import { useState, useSyncExternalStore } from "react";
import { AirportField } from "@/components/AirportField";
import { useI18n } from "@/components/LanguageProvider";
import { isoDate } from "@/lib/format";

export interface SearchValues {
  origin: string;
  destination: string;
  date: string;
  returnDate: string;
  round: boolean;
  bags: boolean;
  adults: number;
}

const noop = () => () => {};

export function SearchForm({ initial }: { initial?: SearchValues }) {
  const router = useRouter();
  const { t } = useI18n();
  // Dates depend on the visitor's clock, so they are only computed in the browser.
  const today = useSyncExternalStore(noop, () => isoDate(0), () => "");
  const defaultDate = useSyncExternalStore(noop, () => isoDate(45), () => "");
  const [origin, setOrigin] = useState(initial?.origin ?? "LHR");
  const [destination, setDestination] = useState(initial?.destination ?? "SIN");
  const [chosenDate, setDate] = useState(initial?.date ?? "");
  const [chosenReturn, setReturn] = useState(initial?.returnDate ?? "");
  const [round, setRound] = useState(initial?.round ?? false);
  const [bags, setBags] = useState(initial?.bags ?? false);
  const [adults, setAdults] = useState(initial?.adults ?? 1);
  const [error, setError] = useState("");
  const date = chosenDate || defaultDate;
  const minReturn = date ? isoDate(2, date) : "";
  const returnDate = chosenReturn && chosenReturn >= minReturn ? chosenReturn : date ? isoDate(21, date) : "";

  function submit(e: React.FormEvent) {
    e.preventDefault();
    if (!origin || !destination) return setError(t.search.errAirports);
    if (origin === destination) return setError(t.search.errSame);
    if (!date || date < today) return setError(t.search.errDate);
    if (round && returnDate < minReturn) return setError(t.search.errReturn);
    setError("");
    const params = new URLSearchParams({ origin, destination, date, adults: String(adults) });
    if (round) params.set("return", returnDate);
    if (bags) params.set("bags", "1");
    router.push(`/flights/search?${params}`);
  }

  return (
    <form onSubmit={submit} noValidate aria-label={t.search.label} className="rounded-2xl border border-sand-200 bg-ivory-0 p-4 text-espresso-900 shadow-lg sm:p-5">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div role="group" aria-label={t.search.tripType} className="flex rounded-full bg-latte-100 p-1">
          {[false, true].map((value) => (
            <button key={String(value)} type="button" aria-pressed={round === value} onClick={() => setRound(value)}
              className={`min-h-9 cursor-pointer rounded-full px-4 text-sm font-semibold ${round === value ? "bg-espresso-900 text-ivory-0" : "text-bark-600 hover:text-espresso-900"}`}>
              {value ? t.search.roundTrip : t.search.oneWay}
            </button>
          ))}
        </div>
        <label className="flex cursor-pointer items-center gap-2 text-sm font-medium text-espresso-900">
          <Luggage aria-hidden className="size-4 text-cognac-600" />
          {t.search.baggageToggle}
          <input type="checkbox" role="switch" checked={bags} onChange={(e) => setBags(e.target.checked)} className="peer sr-only" />
          <span aria-hidden className="relative h-6 w-11 rounded-full bg-almond-200 transition peer-checked:bg-cognac-600 peer-focus-visible:outline-2 peer-focus-visible:outline-offset-2 peer-focus-visible:outline-cognac-600 after:absolute after:top-0.5 after:left-0.5 after:size-5 after:rounded-full after:bg-ivory-0 after:transition peer-checked:after:translate-x-5" />
        </label>
      </div>

      <div className="grid gap-3 md:grid-cols-[1fr_auto_1fr] md:items-end">
        <AirportField label={t.search.from} value={origin} onChange={setOrigin} />
        <button type="button" aria-label={t.search.swap} title={t.search.swap} className="btn-secondary justify-self-center px-3"
          onClick={() => { setOrigin(destination); setDestination(origin); }}>
          <ArrowLeftRight aria-hidden className="size-4" />
        </button>
        <AirportField label={t.search.to} value={destination} onChange={setDestination} />
      </div>

      <div className={`mt-3 grid gap-3 sm:grid-cols-2 lg:items-end ${round ? "lg:grid-cols-[1fr_1fr_1fr_auto]" : "lg:grid-cols-[1fr_1fr_auto]"}`}>
        <label>
          <span className="label">{t.search.depart}</span>
          <input type="date" className="field" min={today} value={date} onChange={(e) => setDate(e.target.value)} />
        </label>
        {round && (
          <label>
            <span className="label">{t.search.ret}</span>
            <input type="date" className="field" min={minReturn} value={returnDate} onChange={(e) => setReturn(e.target.value)} />
          </label>
        )}
        <label>
          <span className="label">{t.search.passengers}</span>
          <select className="field" value={adults} onChange={(e) => setAdults(Number(e.target.value))}>
            {[1, 2, 3, 4, 5, 6].map((n) => <option key={n} value={n}>{t.search.adults(n)}</option>)}
          </select>
        </label>
        <button type="submit" className="btn-primary gap-2 px-7 sm:col-span-2 lg:col-span-1">
          <Search aria-hidden className="size-4" />
          {t.search.submit}
        </button>
      </div>
      {error && <p role="alert" className="alert mt-3">{error}</p>}
    </form>
  );
}
