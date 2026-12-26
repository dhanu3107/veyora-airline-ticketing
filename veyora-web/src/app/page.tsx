import { Luggage, ShieldCheck, WalletCards } from "lucide-react";
import { HeroArcs } from "@/components/HeroArcs";
import { PopularRoutes } from "@/components/PopularRoutes";
import { SearchForm } from "@/components/SearchForm";
import { getDict } from "@/lib/lang-server";

const TRUST_ICONS = [Luggage, WalletCards, ShieldCheck];

export default async function HomePage() {
  const t = await getDict();
  return (
    <div className="-mb-16">
      <section className="hero-bg relative overflow-hidden pt-10 pb-28 text-ivory-0 sm:pt-16">
        <HeroArcs />
        <div className="container-page relative">
          <h1 className="max-w-4xl text-3xl leading-tight text-balance font-bold tracking-tight sm:text-5xl sm:leading-tight">{t.home.headline}</h1>
          <p className="mt-4 max-w-2xl text-base text-almond-200 sm:text-lg">{t.home.subtitle}</p>
        </div>
      </section>
      <div className="container-page relative z-10 -mt-20"><SearchForm /></div>

      <ul className="container-page mt-8 grid gap-4 md:grid-cols-3">
        {t.home.trust.map(([title, text], i) => {
          const Icon = TRUST_ICONS[i];
          return (
            <li key={title} className="flex items-start gap-3 rounded-xl border border-sand-200 bg-latte-100/70 p-4">
              <span className="grid size-10 shrink-0 place-items-center rounded-full bg-bronze-500/15 text-cognac-600"><Icon aria-hidden className="size-5" /></span>
              <span>
                <span className={i < 2 ? "tag-bag !bg-ivory-0 text-left" : "block text-sm font-semibold text-espresso-900"}>{title}</span>
                <span className="mt-1 block text-xs leading-5 text-bark-600">{text}</span>
              </span>
            </li>
          );
        })}
      </ul>

      <section className="mt-10 bg-cream-50 py-12" aria-labelledby="routes-heading">
        <div className="container-page">
          <h2 id="routes-heading" className="text-xl font-bold text-espresso-900">{t.home.routes}</h2>
          <PopularRoutes />
        </div>
      </section>

      <section className="border-y border-sand-200 bg-latte-100/55 py-12" aria-labelledby="how-heading">
        <div className="container-page">
          <h2 id="how-heading" className="text-xl font-bold text-espresso-900">{t.home.how}</h2>
          <ol className="mt-4 grid gap-4 md:grid-cols-3">
            {t.home.steps.map(([title, text], i) => (
              <li key={title} className="card p-5">
                <p className="text-xs font-bold tracking-wide text-cognac-600 uppercase">{t.home.step(i + 1)}</p>
                <h3 className="mt-1 font-semibold text-espresso-900">{title}</h3>
                <p className="mt-2 text-sm leading-6 text-bark-600">{text}</p>
              </li>
            ))}
          </ol>
        </div>
      </section>
    </div>
  );
}
