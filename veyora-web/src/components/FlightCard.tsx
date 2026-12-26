"use client";

import { Plane } from "lucide-react";
import { AirlineBadge } from "@/components/AirlineBadge";
import { useI18n } from "@/components/LanguageProvider";
import { clockTime, dayOffset, duration } from "@/lib/format";
import type { FlightOffer } from "@/lib/types";

interface Props {
  offer: FlightOffer;
  adults: number;
  onSelect: () => void;
}

export function FlightCard({ offer, adults, onSelect }: Props) {
  const { t, city, money } = useI18n();
  const extraDays = dayOffset(offer.depart_time, offer.arrive_time);
  const transit = offer.layovers.map((l) => t.flight.layover(duration(l.duration_minutes), city(l.airport), l.airport)).join(", ");
  const line = <span className="h-px flex-1 bg-almond-200" />;
  const dot = <span className="size-2 shrink-0 rounded-full border-2 border-bronze-500 bg-ivory-0" />;

  return (
    <article className="card overflow-hidden transition hover:border-mocha-700 hover:shadow-md" aria-label={`${offer.airline}, ${money(offer.final_price, offer.currency)}`}>
      <div className="flex flex-col md:flex-row">
        <div className="min-w-0 flex-1 p-5">
          <div className="flex items-center gap-3">
            <AirlineBadge code={offer.airline_code} />
            <div>
              <p className="text-sm font-semibold text-espresso-900">{offer.airline}</p>
              <p className="text-xs text-bark-600">{offer.flight_numbers.join(" · ")}</p>
            </div>
          </div>

          <div className="mt-5 flex items-center gap-3 sm:gap-4">
            <div>
              <p className="text-2xl font-bold tabular-nums">{clockTime(offer.depart_time)}</p>
              <p className="text-xs font-semibold text-bark-600">{offer.origin}</p>
            </div>
            <div className="flex-1 text-center">
              <p className="text-xs text-bark-600">{duration(offer.duration_minutes)}</p>
              <div aria-hidden className="my-1.5 flex items-center gap-1.5">
                {dot}{line}<Plane className="size-4 shrink-0 rotate-45 text-espresso-900" />{line}{dot}
              </div>
            </div>
            <div className="text-right">
              <p className="text-2xl font-bold tabular-nums">
                {clockTime(offer.arrive_time)}
                {extraDays !== 0 && <sup className="ml-0.5 text-xs font-semibold text-red-700">{extraDays > 0 ? `+${extraDays}` : extraDays}</sup>}
              </p>
              <p className="text-xs font-semibold text-bark-600">{offer.destination}</p>
            </div>
          </div>
          <p className="mt-3 text-center">
            <span className="inline-block rounded-full border border-sand-200 bg-latte-100 px-3 py-1 text-xs font-medium text-espresso-900">
              {offer.stops === 0 ? t.flight.direct : `${t.flight.stops(offer.stops)} · ${transit}`}
            </span>
          </p>
          <p className="mt-4 flex flex-wrap gap-2">
            <span className={offer.checked_kg ? "tag-bag" : "tag"}>{offer.checked_kg ? t.flight.bag(offer.checked_kg) : offer.baggage}</span>
            {offer.is_student && <span className="tag">{t.flight.student}</span>}
          </p>
        </div>

        <div className="flex items-center justify-between gap-4 border-t border-sand-200 bg-latte-100/60 p-5 md:w-56 md:flex-col md:justify-center md:border-t-0 md:border-l md:text-center">
          <div>
            <p className="text-3xl font-bold text-espresso-900 tabular-nums">{money(offer.final_price, offer.currency)}</p>
            <p className="text-xs text-bark-600">{t.flight.total(adults)}</p>
          </div>
          <button type="button" className="btn-primary md:w-full" onClick={onSelect}>{t.flight.select}</button>
        </div>
      </div>

      <details className="border-t border-sand-200 px-5 py-3 text-sm">
        <summary className="cursor-pointer font-medium text-espresso-900">{t.flight.details}</summary>
        <div className="mt-3 grid gap-6 pb-2 md:grid-cols-2">
          <ul className="space-y-2 text-bark-600">
            {offer.segments.map((s) => (
              <li key={s.flight_number + s.depart_time}>
                <span className="font-medium text-espresso-900">{s.flight_number}</span> {city(s.origin)} {clockTime(s.depart_time)} → {city(s.destination)} {clockTime(s.arrive_time)}
                {s.duration_minutes > 0 && ` (${duration(s.duration_minutes)})`}
              </li>
            ))}
            <li className="text-xs">{t.flight.local}</li>
          </ul>
          <dl className="space-y-1.5">
            <div className="flex justify-between gap-3"><dt className="text-bark-600">{t.flight.fare}</dt><dd className="tabular-nums">{money(offer.final_price, offer.currency)}</dd></div>
            <div className="flex justify-between gap-3"><dt className="text-bark-600">{t.flight.surcharge}</dt><dd className="tabular-nums">{money(0, offer.currency)}</dd></div>
            <div className="flex justify-between gap-3 border-t border-sand-200 pt-1.5 font-semibold"><dt>{t.flight.totalLabel}</dt><dd className="tabular-nums">{money(offer.final_price, offer.currency)}</dd></div>
          </dl>
        </div>
      </details>
    </article>
  );
}
