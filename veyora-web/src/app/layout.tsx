import type { Metadata } from "next";
import { Inter, Playfair_Display } from "next/font/google";
import { LanguageProvider } from "@/components/LanguageProvider";
import { SiteFooter } from "@/components/SiteFooter";
import { SiteHeader } from "@/components/SiteHeader";
import { DICTS } from "@/lib/i18n";
import { getLang } from "@/lib/lang-server";
import "./globals.css";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });
const playfair = Playfair_Display({ subsets: ["latin"], variable: "--font-playfair" });

export const metadata: Metadata = {
  title: { default: "Veyora · Global student and expat flights", template: "%s · Veyora" },
  description: "Portfolio prototype of a student-friendly flight search and booking-request service.",
  robots: { index: false, follow: false },
};

export default async function RootLayout({ children }: { children: React.ReactNode }) {
  const lang = await getLang();
  return (
    <html lang={lang} className={`${inter.variable} ${playfair.variable}`}>
      <body className="flex min-h-screen flex-col">
        <LanguageProvider lang={lang}>
          <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:z-50 focus:bg-ivory-0 focus:p-3">
            {DICTS[lang].nav.skip}
          </a>
          <SiteHeader />
          <main id="main" className="flex-1 pb-16">{children}</main>
          <SiteFooter />
        </LanguageProvider>
      </body>
    </html>
  );
}
