import type { Metadata } from "next";
import { Suspense } from "react";
import { getDict } from "@/lib/lang-server";
import { SearchResults } from "./SearchResults";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getDict()).titles.results };
}

export default async function Page() {
  const t = await getDict();
  return (
    <Suspense fallback={<p className="container-page py-10 text-bark-600">{t.search.loading}</p>}>
      <SearchResults />
    </Suspense>
  );
}
