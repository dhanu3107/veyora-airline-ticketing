import type { Metadata } from "next";
import { getDict } from "@/lib/lang-server";
import { Checkout } from "./Checkout";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getDict()).titles.checkout };
}

export default async function Page({ params }: PageProps<"/checkout/[offerId]">) {
  const { offerId } = await params;
  return <Checkout offerId={decodeURIComponent(offerId)} />;
}
