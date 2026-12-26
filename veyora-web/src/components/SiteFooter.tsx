"use client";

import Link from "next/link";
import { useI18n } from "@/components/LanguageProvider";

export function SiteFooter() {
  const { t } = useI18n();
  return (
    <footer className="border-t border-bronze-500/25 bg-espresso-950">
      <div className="container-page flex flex-col gap-2 py-7 text-xs text-almond-200 sm:flex-row sm:justify-between">
        <p>{t.footer.notice}</p>
        <Link href="/privacy" className="font-medium text-almond-200 underline-offset-4 hover:text-ivory-0 hover:underline">{t.footer.privacy}</Link>
      </div>
    </footer>
  );
}
