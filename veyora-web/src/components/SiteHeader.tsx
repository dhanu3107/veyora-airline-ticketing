"use client";

import Link from "next/link";
import { BrandLogo } from "@/components/BrandLogo";
import { useI18n } from "@/components/LanguageProvider";
import { LanguageSwitcher } from "@/components/LanguageSwitcher";

export function SiteHeader() {
  const { t } = useI18n();
  return (
    <header className="border-b border-bronze-500/20 bg-espresso-950 text-ivory-0">
      <div className="container-page flex min-h-16 flex-wrap items-center justify-between gap-x-6 gap-y-2 py-3">
        <Link href="/" aria-label="Veyora Airline Ticketing"><BrandLogo /></Link>
        <div className="flex flex-wrap items-center gap-x-6 gap-y-2">
          <nav aria-label="Main" className="flex gap-5 text-sm font-medium text-almond-200 sm:gap-7">
            <Link href="/" className="hover:text-ivory-0">{t.nav.flights}</Link>
            <Link href="/track" className="hover:text-ivory-0">{t.nav.track}</Link>
            <Link href="/admin/dashboard" className="hover:text-ivory-0">{t.nav.staff}</Link>
          </nav>
          <LanguageSwitcher />
        </div>
      </div>
    </header>
  );
}
