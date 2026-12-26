"use client";

import { useRouter } from "next/navigation";
import { useI18n } from "@/components/LanguageProvider";
import { LANG_COOKIE, LANGS } from "@/lib/i18n";

const NAMES = { en: "English", de: "Deutsch", si: "සිංහල" };

export function LanguageSwitcher() {
  const router = useRouter();
  const { lang, t } = useI18n();
  return (
    <div role="group" aria-label={t.nav.language} className="flex rounded-lg border border-bronze-500/30 p-0.5">
      {LANGS.map((code) => (
        <button
          key={code}
          type="button"
          lang={code}
          aria-label={NAMES[code]}
          aria-pressed={lang === code}
          onClick={() => {
            document.cookie = `${LANG_COOKIE}=${code}; path=/; max-age=31536000; samesite=lax`;
            router.refresh();
          }}
          className={`cursor-pointer rounded-md px-2.5 py-1 text-xs font-semibold ${lang === code ? "bg-ivory-0 text-espresso-900" : "text-almond-200 hover:text-ivory-0"}`}
        >
          {code.toUpperCase()}
        </button>
      ))}
    </div>
  );
}
