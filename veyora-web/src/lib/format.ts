import type { Lang } from "@/lib/i18n";

// Fixed names instead of Intl dates: Node and browsers ship different locale data (notably for Sinhala),
// which makes server and client render different text.
const DAYS: Record<Lang, string[]> = {
  en: ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"],
  de: ["So.", "Mo.", "Di.", "Mi.", "Do.", "Fr.", "Sa."],
  si: ["ඉරිදා", "සඳුදා", "අඟහරුවාදා", "බදාදා", "බ්‍රහස්පතින්දා", "සිකුරාදා", "සෙනසුරාදා"],
};
const MONTHS: Record<Lang, string[]> = {
  en: ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
  de: ["Jan.", "Feb.", "März", "Apr.", "Mai", "Juni", "Juli", "Aug.", "Sept.", "Okt.", "Nov.", "Dez."],
  si: ["ජනවාරි", "පෙබරවාරි", "මාර්තු", "අප්‍රේල්", "මැයි", "ජූනි", "ජූලි", "අගෝස්තු", "සැප්තැම්බර්", "ඔක්තෝබර්", "නොවැම්බර්", "දෙසැම්බර්"],
};

export function makeFormatters(lang: Lang) {
  const locale = lang === "de" ? "de-DE" : "en-IE";
  return {
    money: (value: number, currency = "EUR") => new Intl.NumberFormat(locale, { style: "currency", currency }).format(value),
    /** "2027-02-01" -> "Mon, 1 Feb 2027" (date only, no time zone shifting). */
    longDate: (value: string) => {
      const d = new Date(`${value.slice(0, 10)}T00:00:00Z`);
      if (Number.isNaN(d.getTime())) return value;
      const day = `${d.getUTCDate()}${lang === "de" ? "." : ""}`;
      return `${DAYS[lang][d.getUTCDay()]}, ${day} ${MONTHS[lang][d.getUTCMonth()]} ${d.getUTCFullYear()}`;
    },
  };
}

export const duration = (minutes: number) => `${Math.floor(minutes / 60)}h ${String(minutes % 60).padStart(2, "0")}m`;

export const clockTime = (dateTime: string) => dateTime.slice(11, 16);

export const dayOffset = (from: string, to: string) =>
  Math.round((Date.parse(to.slice(0, 10)) - Date.parse(from.slice(0, 10))) / 86_400_000);

const pad = (n: number) => String(n).padStart(2, "0");

/** Local calendar date as YYYY-MM-DD, `days` from today or from `base`. */
export function isoDate(days = 0, base?: string): string {
  const d = base ? new Date(`${base}T12:00:00`) : new Date();
  d.setDate(d.getDate() + days);
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}
