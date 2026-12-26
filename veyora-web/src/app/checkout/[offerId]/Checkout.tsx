"use client";

import { GraduationCap } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { useI18n } from "@/components/LanguageProvider";
import { StatusSteps } from "@/components/StatusSteps";
import { API_URL, ApiError, postJson } from "@/lib/api";
import { errorText } from "@/lib/errors";
import { clockTime, duration } from "@/lib/format";
import { save, useSessionValue } from "@/lib/session";
import { isUniversityEmail } from "@/lib/university";
import type { Confirmation, FlightOffer } from "@/lib/types";

interface Selection {
  offer: FlightOffer;
  returnOffer?: FlightOffer;
  adults: number;
  date: string;
  returnDate?: string;
  searchUrl: string;
}

const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const NAME = /^\p{L}+(?:[ .'-]+\p{L}+)*\.?$/u;
const PHONE = /^\+[1-9]\d{6,14}$/;
export function Checkout({ offerId }: { offerId: string }) {
  const selection = useSessionValue<Selection>(`offer:${offerId}`);
  const confirmation = useSessionValue<Confirmation>(`confirmation:${offerId}`);
  const { t } = useI18n();

  if (selection === undefined) return <p className="container-page py-10 text-bark-600">…</p>;
  if (confirmation) return <Confirmed data={confirmation} />;
  if (!selection) {
    return (
      <div className="container-page py-20 text-center">
        <h1 className="text-xl font-bold text-espresso-900">{t.checkout.none}</h1>
        <p className="mt-2 text-bark-600">{t.checkout.noneText}</p>
        <Link href="/" className="btn-primary mt-6">{t.checkout.searchFlights}</Link>
      </div>
    );
  }
  return <PassengerForm offerId={offerId} selection={selection} />;
}

function PassengerForm({ offerId, selection }: { offerId: string; selection: Selection }) {
  const { offer, returnOffer, adults, date, returnDate, searchUrl } = selection;
  const { t, city, money, longDate } = useI18n();
  const legs = returnOffer ? [{ o: offer, day: date, title: t.checkout.outbound }, { o: returnOffer, day: returnDate ?? "", title: t.checkout.inbound }]
    : [{ o: offer, day: date, title: "" }];
  const total = legs.reduce((sum, leg) => sum + leg.o.final_price, 0);
  const [form, setForm] = useState({ given: "", surname: "", email: "", whatsapp: "", consent: false });
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [submitError, setSubmitError] = useState<unknown>(null);
  const [sending, setSending] = useState(false);

  const email = form.email.trim();
  const student = isUniversityEmail(email);
  const set = (key: keyof typeof form) => (e: React.ChangeEvent<HTMLInputElement>) =>
    setForm({ ...form, [key]: key === "consent" ? e.target.checked : e.target.value });

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    const given = form.given.trim();
    const surname = form.surname.trim();
    const phone = form.whatsapp.replace(/[\s\-().]/g, "");
    const next: Record<string, string> = {};
    if (!NAME.test(given)) next.given = t.checkout.errGiven;
    if (!NAME.test(surname)) next.surname = t.checkout.errSurname;
    if (!EMAIL.test(email)) next.email = t.checkout.errEmail;
    if (!PHONE.test(phone)) next.whatsapp = t.checkout.errPhone;
    if (!form.consent) next.consent = t.checkout.errConsent;
    setErrors(next);
    setSubmitError(null);
    if (Object.keys(next).length) return;

    setSending(true);
    try {
      const result = await postJson<Confirmation>(`${API_URL}/api/v1/bookings`, {
        offer_token: offer.offer_token,
        return_offer_token: returnOffer?.offer_token ?? null,
        passenger_name: `${given} ${surname}`,
        email,
        whatsapp: phone,
        dsgvo_consent: form.consent,
      });
      save(`confirmation:${offerId}`, result);
      window.scrollTo(0, 0);
    } catch (error) {
      setSubmitError(error);
      setSending(false);
    }
  }

  const expired = submitError instanceof ApiError && ["offer_expired", "invalid_offer", "invalid_return"].includes(submitError.code);

  const input = (key: "given" | "surname" | "email" | "whatsapp", label: string, props: React.InputHTMLAttributes<HTMLInputElement>) => (
    <div>
      <label htmlFor={key} className="label">{label}</label>
      <input id={key} className="field" value={form[key]} onChange={set(key)} aria-invalid={!!errors[key]}
        aria-describedby={errors[key] ? `${key}-error` : undefined} required {...props} />
      {errors[key] && <p id={`${key}-error`} className="mt-1 text-xs text-red-700">{errors[key]}</p>}
    </div>
  );

  return (
    <div className="container-page py-8">
      <Link href={searchUrl} className="text-sm font-medium text-espresso-900 underline-offset-4 hover:underline">{t.checkout.back}</Link>
      <h1 className="mt-3 text-2xl font-bold text-espresso-900">{t.checkout.title}</h1>
      <div className="mt-6 grid gap-6 lg:grid-cols-[1fr_22rem] lg:items-start">
        <form onSubmit={submit} noValidate className="card space-y-4 p-5">
          <p className="text-sm text-bark-600">{adults > 1 ? t.checkout.lead(adults) : t.checkout.single}</p>
          <div className="grid gap-4 sm:grid-cols-2">
            {input("given", t.checkout.given, { autoComplete: "given-name", maxLength: 40 })}
            {input("surname", t.checkout.surname, { autoComplete: "family-name", maxLength: 39 })}
          </div>
          {input("email", t.checkout.email, { type: "email", autoComplete: "email", placeholder: "name@university.edu" })}
          {student && (
            <div role="status" className="flex items-start gap-3 rounded-lg border border-cognac-600/30 bg-latte-100 px-4 py-3">
              <GraduationCap aria-hidden className="mt-0.5 size-5 shrink-0 text-cognac-600" />
              <div>
                <p className="text-sm font-semibold text-cognac-600">{t.checkout.uni}</p>
                <p className="text-xs text-bark-600">{t.checkout.uniNote}</p>
              </div>
            </div>
          )}
          {input("whatsapp", t.checkout.whatsapp, { type: "tel", autoComplete: "tel", placeholder: "+49 151 2345678" })}

          <div>
            <label className="flex items-start gap-3 text-sm leading-6">
              <input type="checkbox" className="mt-1 size-4 accent-espresso-900" checked={form.consent} onChange={set("consent")} />
              <span>
                {t.checkout.consent}{" "}
                <Link href="/privacy" target="_blank" className="font-medium text-espresso-900 underline">{t.checkout.seePrivacy}</Link>
              </span>
            </label>
            {errors.consent && <p className="mt-1 text-xs text-red-700">{errors.consent}</p>}
          </div>

          <p className="rounded-lg bg-latte-100 px-4 py-3 text-sm text-bark-600">{t.checkout.demo}</p>
          {submitError !== null && (
            <div role="alert" className="alert">
              {errorText(t, submitError)}{" "}
              {expired && <Link href={searchUrl} className="font-semibold underline">{t.checkout.again}</Link>}
            </div>
          )}
          <button type="submit" className="btn-primary w-full sm:w-auto" disabled={sending}>
            {sending ? t.checkout.sending : t.checkout.send}
          </button>
        </form>

        <aside className="card p-5 text-sm" aria-label={t.checkout.yourFlight}>
          <h2 className="font-semibold text-espresso-900">{t.checkout.yourFlight}</h2>
          {legs.map(({ o, day, title }) => (
            <div key={o.offer_id} className="mt-3 border-b border-sand-200 pb-3">
              {title && <p className="text-xs font-semibold text-espresso-900">{title}</p>}
              <p className="font-medium">{t.routes.title(city(o.origin), city(o.destination))}</p>
              <p className="text-bark-600">{longDate(day)} · {clockTime(o.depart_time)} · {duration(o.duration_minutes)}</p>
              <p className="text-bark-600">{o.airline} {o.flight_numbers.join(" · ")}</p>
              {o.layovers.map((l) => (
                <p key={l.airport} className="text-bark-600">{t.flight.layover(duration(l.duration_minutes), city(l.airport), l.airport)}</p>
              ))}
              <p className="mt-2"><span className={o.checked_kg ? "tag-bag" : "tag"}>{o.checked_kg ? t.flight.bag(o.checked_kg) : o.baggage}</span></p>
            </div>
          ))}
          <dl className="mt-4 space-y-1.5">
            <div className="flex justify-between gap-3"><dt className="text-bark-600">{t.flight.fare}</dt><dd className="shrink-0">{money(total, offer.currency)}</dd></div>
            <div className="flex justify-between gap-3"><dt className="text-bark-600">{t.flight.surcharge}</dt><dd className="shrink-0">{money(0, offer.currency)}</dd></div>
            <div className="flex justify-between gap-3 text-base font-bold text-espresso-900"><dt>{t.flight.totalLabel}</dt><dd>{money(total, offer.currency)}</dd></div>
          </dl>
        </aside>
      </div>
    </div>
  );
}

function Confirmed({ data }: { data: Confirmation }) {
  const { t, city, money, longDate } = useI18n();
  const pay = data.payment_instructions;
  const [origin, destination] = data.route.split("-");
  // Placeholder text only: this prototype never shows bank account details.
  const rows = [
    [t.confirm.recipient, t.confirm.recipientValue],
    [t.confirm.account, t.confirm.accountValue],
    [t.confirm.amount, money(pay.amount, pay.currency)],
    [t.confirm.reference, pay.payment_reference],
  ];
  const methods = [
    { title: t.confirm.sepa, note: t.confirm.sepaFor },
    { title: t.confirm.wise, note: t.confirm.wiseFor },
  ];
  return (
    <div className="container-page max-w-3xl py-10">
      <p className="text-sm font-semibold text-espresso-900">{t.confirm.received}</p>
      <h1 className="mt-1 text-2xl font-bold text-espresso-900">{t.confirm.title(data.reference_code)}</h1>
      <p className="mt-2 text-bark-600">{t.confirm.keep}</p>
      <StatusSteps status={data.status} />

      <section className="mt-6" aria-labelledby="pay-heading">
        <h2 id="pay-heading" className="font-semibold text-espresso-900">{t.confirm.pay}</h2>
        <p className="mt-1 text-sm text-bark-600">{t.confirm.choose}</p>
        <div className="mt-3 grid gap-3 sm:grid-cols-2">
          {methods.map(({ title, note }) => (
            <div key={title} className="card p-4">
              <h3 className="text-sm font-semibold text-espresso-900">{title}</h3>
              <p className="text-xs text-bark-600">{note}</p>
              <dl className="mt-3 divide-y divide-sand-200 text-sm">
                {rows.map(([term, value]) => (
                  <div key={term} className="py-2"><dt className="text-xs text-bark-600">{term}</dt><dd className="font-medium">{value}</dd></div>
                ))}
              </dl>
            </div>
          ))}
        </div>
        <p className="mt-3 rounded-lg border border-cognac-600/25 bg-latte-100 px-4 py-3 text-sm text-espresso-900">{t.confirm.warning}</p>
      </section>

      <section className="card mt-4 space-y-3 p-5 text-sm" aria-label={t.checkout.yourFlight}>
        <div>
          <p className="font-medium">{t.routes.title(city(origin), city(destination))} · {longDate(data.departure_date)}</p>
          <p className="text-bark-600">{data.airline} {data.flight_numbers.join(" · ")} · {t.search.adults(data.passengers)}</p>
        </div>
        {data.return_date && (
          <div>
            <p className="font-medium">{t.routes.title(city(destination), city(origin))} · {longDate(data.return_date)}</p>
            <p className="text-bark-600">{data.return_airline} {data.return_flight_numbers.join(" · ")}</p>
          </div>
        )}
      </section>

      <Link href={`/track?ref=${data.reference_code}`} className="btn-primary mt-6">{t.confirm.trackIt}</Link>
    </div>
  );
}
