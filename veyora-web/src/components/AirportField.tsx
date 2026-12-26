"use client";

import { useId, useState } from "react";
import { useI18n } from "@/components/LanguageProvider";
import { findAirport, searchAirports } from "@/lib/airports";

interface Props {
  label: string;
  value: string;
  onChange: (code: string) => void;
  invalid?: boolean;
}

/** Accessible searchable airport combobox (city, airport, country or IATA code). */
export function AirportField({ label, value, onChange, invalid }: Props) {
  const id = useId();
  const { t, city } = useI18n();
  const labelFor = (code: string) => (findAirport(code) ? `${city(code)} (${code})` : code);
  const [query, setQuery] = useState<string | null>(null); // null = not typing
  const [active, setActive] = useState(0);
  const open = query !== null;

  const typed = (query ?? "").trim().toUpperCase();
  const listed = searchAirports(query ?? "", city);
  // Any three-letter IATA code can be used, even if it is not in the list.
  const custom = /^[A-Z]{3}$/.test(typed) && !findAirport(typed)
    ? [{ code: typed, city: "", name: t.search.useCode(typed), country: "" }] : [];
  const matches = [...custom, ...listed];

  const choose = (code: string) => {
    onChange(code);
    setQuery(null);
  };

  return (
    <div className="relative">
      <label htmlFor={id} className="label">{label}</label>
      <input
        id={id}
        className="field"
        role="combobox"
        aria-expanded={open}
        aria-controls={`${id}-list`}
        aria-autocomplete="list"
        aria-activedescendant={open && matches[active] ? `${id}-${matches[active].code}` : undefined}
        aria-invalid={invalid}
        autoComplete="off"
        placeholder={t.search.airportPlaceholder}
        value={query ?? (value ? labelFor(value) : "")}
        onFocus={(e) => e.target.select()}
        onClick={() => { setQuery(""); setActive(0); }}
        onChange={(e) => { setQuery(e.target.value); setActive(0); }}
        onBlur={() => {
          if (/^[A-Z]{3}$/.test(typed)) onChange(typed); // a typed code counts without picking from the list
          setQuery(null);
        }}
        onKeyDown={(e) => {
          if (e.key === "ArrowDown" || e.key === "ArrowUp") {
            e.preventDefault();
            if (!open) { setQuery(""); return; }
            const step = e.key === "ArrowDown" ? 1 : -1;
            setActive((i) => (i + step + matches.length) % Math.max(matches.length, 1));
          } else if (e.key === "Enter" && open) {
            e.preventDefault();
            if (matches[active]) choose(matches[active].code);
          } else if (e.key === "Escape") {
            setQuery(null);
          }
        }}
      />
      {open && (
        <ul id={`${id}-list`} role="listbox" aria-label={label}
          className="absolute z-20 mt-1 max-h-72 w-full min-w-64 overflow-auto rounded-lg border border-sand-200 bg-ivory-0 py-1 shadow-lg">
          {matches.length === 0 && <li className="px-3 py-2 text-sm text-bark-600">{t.search.noAirport}</li>}
          {matches.map((a, i) => (
            <li
              key={a.code}
              id={`${id}-${a.code}`}
              role="option"
              aria-selected={i === active}
              className={`flex cursor-pointer items-center justify-between gap-3 px-3 py-2 ${i === active ? "bg-latte-100" : ""}`}
              onMouseDown={(e) => { e.preventDefault(); choose(a.code); }}
              onMouseEnter={() => setActive(i)}
            >
              <span>
                <span className="block text-sm font-medium">{a.country ? `${city(a.code)}, ${a.country}` : a.name}</span>
                {a.country && <span className="block text-xs text-bark-600">{a.name}</span>}
              </span>
              <span className="text-sm font-semibold text-espresso-900">{a.code}</span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
