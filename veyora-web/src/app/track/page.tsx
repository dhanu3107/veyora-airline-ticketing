import type { Metadata } from "next";
import { getDict } from "@/lib/lang-server";
import { TrackForm } from "./TrackForm";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getDict()).titles.track };
}

export default async function Page({ searchParams }: PageProps<"/track">) {
  const { ref } = await searchParams;
  return <TrackForm initialRef={typeof ref === "string" ? ref : ""} />;
}
