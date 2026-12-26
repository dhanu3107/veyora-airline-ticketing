import type { Metadata } from "next";
import { Dashboard } from "./Dashboard";

export const metadata: Metadata = { title: "Operations dashboard" };

export default function Page() {
  return <Dashboard />;
}
