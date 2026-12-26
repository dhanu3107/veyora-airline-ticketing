"use client";

import { PlaneTakeoff } from "lucide-react";
import Link from "next/link";
import { useEffect, useState, useSyncExternalStore } from "react";
import { useI18n } from "@/components/LanguageProvider";
import { API_URL, request } from "@/lib/api";
import { isoDate } from "@/lib/format";
import type { SearchResponse } from "@/lib/types";

const ROUTES = [["MUC", "CMB"], ["DXB", "CMB"], ["ICN", "CMB"], ["LHR", "SIN"]];
const noop = () => () => {};

export function PopularRoutes() {
  const date = useSyncExternalStore(noop, () => isoDate(45), () => "");
  return (
    <ul className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {ROUTES.map(([origin, destination]) => <RouteCard key={origin + destination} origin={origin} destination={destination} date={date} />)}
    </ul>
  );
}

function RouteCard({ origin, destination, date }: { origin: string; destination: string; date: string }) {
  const { t, city, money } = useI18n();
  const [offer, setOffer] = useState<{ price: number; airlines: number } | null>(null);

  // Starting fares come from a live search, so they always match the results page.
  useEffect(() => {
    if (!date) return;
    const controller = new AbortController();
    const query = new URLSearchParams({ origin, destination, departure_date: date, adults: "1" });
    request<SearchResponse>(`${API_URL}/api/v1/flights/search?${query}`, { signal: controller.signal })
      .then(({ offers }) => {
        if (offers.length) setOffer({ price: Math.min(...offers.map((o) => o.final_price)), airlines: new Set(offers.map((o) => o.airline)).size });
      })
      .catch(() => {}); // the card still works as a link without a price
    return () => controller.abort();
  }, [origin, destination, date]);

  return (
    <li>
      <Link href={date ? `/flights/search?origin=${origin}&destination=${destination}&date=${date}&adults=1` : "/"}
        className="card flex h-full flex-col overflow-hidden transition hover:-translate-y-0.5 hover:border-mocha-700 hover:shadow-md motion-reduce:hover:translate-y-0">
        <span className="block p-5">
          <PlaneTakeoff aria-hidden className="size-5 text-cognac-600" />
          <span className="mt-3 block font-semibold text-espresso-900">{t.routes.title(city(origin), city(destination))}</span>
          <span className="mt-1 block text-sm text-bark-600">{origin} → {destination} · {t.routes.oneWay}</span>
        </span>
        <span className="mt-auto flex min-h-12 items-center justify-between gap-2 border-t border-sand-200 bg-latte-100 px-5 py-2.5">
          {offer && (
            <>
              <span className="text-lg font-bold text-espresso-900">{t.routes.from(money(offer.price))}</span>
              <span className="tag">{t.routes.airlines(offer.airlines)}</span>
            </>
          )}
        </span>
      </Link>
    </li>
  );
}
