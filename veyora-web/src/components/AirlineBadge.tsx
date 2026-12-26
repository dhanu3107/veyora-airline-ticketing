// Plain lettered badges in airline-like colours. These are not airline logos.
const COLOURS: Record<string, string> = {
  QR: "bg-[#6b0f3a]", EK: "bg-[#c8102e]", WY: "bg-[#0b6e6a]", TK: "bg-[#a4122d]",
  EY: "bg-[#8a6d1d]", GF: "bg-[#80552b]", SQ: "bg-[#1d3461]", LH: "bg-[#05164d]", BA: "bg-[#1f4f91]",
  AF: "bg-[#002157]", KL: "bg-[#0072ad]", CX: "bg-[#005f5b]", ET: "bg-[#2e6b30]", UA: "bg-[#1b4a8a]",
  AC: "bg-[#b0181f]", AA: "bg-[#36495a]", DL: "bg-[#8b1538]", JL: "bg-[#b3001b]", QF: "bg-[#c00018]",
  LA: "bg-[#3a1c71]",
};

export function AirlineBadge({ code }: { code: string }) {
  return (
    <span aria-hidden className={`grid size-9 shrink-0 place-items-center rounded-lg text-xs font-bold tracking-wide text-ivory-0 ${COLOURS[code] ?? "bg-espresso-900"}`}>
      {code}
    </span>
  );
}
