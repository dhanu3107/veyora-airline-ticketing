import type { Metadata } from "next";
import { getDict } from "@/lib/lang-server";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getDict()).titles.privacy };
}

export default async function PrivacyPage() {
  const t = await getDict();
  return (
    <div className="container-page max-w-3xl py-10">
      <h1 className="text-2xl font-bold text-espresso-900">{t.titles.privacy}</h1>
      {t.privacy.map(([title, text]) => (
        <section key={title} className="mt-6">
          <h2 className="font-semibold text-espresso-900">{title}</h2>
          <p className="mt-1.5 leading-7 text-bark-600">{text}</p>
        </section>
      ))}
    </div>
  );
}
