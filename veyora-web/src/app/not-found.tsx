import Link from "next/link";
import { getDict } from "@/lib/lang-server";

export default async function NotFound() {
  const t = await getDict();
  return (
    <div className="container-page py-24 text-center">
      <h1 className="text-2xl font-bold text-espresso-900">{t.notFound.title}</h1>
      <p className="mt-2 text-bark-600">{t.notFound.text}</p>
      <Link href="/" className="btn-primary mt-6">{t.checkout.searchFlights}</Link>
    </div>
  );
}
