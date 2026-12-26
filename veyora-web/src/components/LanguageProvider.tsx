"use client";

import { createContext, useContext, useMemo } from "react";
import { cityOf } from "@/lib/airports";
import { makeFormatters } from "@/lib/format";
import { DICTS, localCity, type Lang } from "@/lib/i18n";

const LangContext = createContext<Lang>("en");

export function LanguageProvider({ lang, children }: { lang: Lang; children: React.ReactNode }) {
  return <LangContext.Provider value={lang}>{children}</LangContext.Provider>;
}

/** Translations plus locale-aware formatting for the current language. */
export function useI18n() {
  const lang = useContext(LangContext);
  return useMemo(() => ({
    lang,
    t: DICTS[lang],
    city: (code: string) => localCity(code, lang, cityOf(code)),
    ...makeFormatters(lang),
  }), [lang]);
}
