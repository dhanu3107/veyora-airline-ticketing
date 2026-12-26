// Fine great-circle style route lines. Linework only, decorative, kept very faint.
export function HeroArcs() {
  return (
    <svg aria-hidden viewBox="0 0 640 420" fill="none" preserveAspectRatio="xMaxYMid slice"
      className="pointer-events-none absolute inset-y-0 right-0 hidden h-full w-[62%] text-bronze-500 opacity-[0.08] md:block">
      <g stroke="currentColor" strokeWidth="1.2" strokeLinecap="round">
        <path d="M40 330C170 90 420 40 610 150" />
        <path d="M90 380C250 170 470 120 630 230" />
        <path d="M10 250C150 40 380 10 560 70" />
        <path d="M200 400C330 260 500 230 640 300" strokeDasharray="2 7" />
      </g>
      <g fill="currentColor">
        <circle cx="40" cy="330" r="3.2" /><circle cx="610" cy="150" r="3.2" />
        <circle cx="90" cy="380" r="3.2" /><circle cx="630" cy="230" r="3.2" />
        <circle cx="10" cy="250" r="3.2" /><circle cx="560" cy="70" r="3.2" />
      </g>
    </svg>
  );
}
