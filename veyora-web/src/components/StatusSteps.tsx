"use client";

import { useI18n } from "@/components/LanguageProvider";
import type { BookingStatus } from "@/lib/types";

const REACHED: Record<BookingStatus, number> = { PENDING_PAYMENT: 1, PAYMENT_VERIFIED: 2, TICKET_ISSUED: 3 };

export function StatusSteps({ status }: { status: BookingStatus }) {
  const { t } = useI18n();
  const reached = REACHED[status];
  return (
    <ol className="mt-5 grid grid-cols-3 gap-2" aria-label={t.status.label}>
      {t.status.steps.map((label, i) => {
        const done = i < reached;
        return (
          <li key={label} aria-current={i === reached - 1 ? "step" : undefined}>
            <div className={`h-1 rounded ${done ? "bg-espresso-900" : "bg-sand-200"}`} />
            <p className={`mt-2 text-sm ${done ? "font-semibold text-espresso-900" : "text-bark-600"}`}>{label}</p>
            <p className="text-xs text-bark-600">{done ? t.status.done : t.status.waiting}</p>
          </li>
        );
      })}
    </ol>
  );
}
