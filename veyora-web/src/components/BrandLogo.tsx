// Compass arc with an aircraft silhouette. Original artwork, not an airline logo.
export function BrandEmblem({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 64 64" fill="none" aria-hidden className={className}>
      <path d="M49 8.5A29 29 0 1 0 58.5 20" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" />
      <circle cx="54.5" cy="13.5" r="2.5" fill="currentColor" />
      <path transform="rotate(45 32 32)" fill="currentColor"
        d="M32 13c1.9 0 3 2.4 3 5.2V27l15 9v4l-15-4.5V45l5 4v3l-8-2.4-8 2.4v-3l5-4v-9.5L14 40v-4l15-9v-8.8c0-2.8 1.1-5.2 3-5.2z" />
    </svg>
  );
}

export function BrandLogo() {
  return (
    <span className="flex items-center gap-3">
      <BrandEmblem className="size-10 shrink-0 text-bronze-500" />
      <span className="flex flex-col">
        <span className="font-brand text-2xl leading-none font-semibold tracking-[0.22em] text-ivory-0 uppercase">Veyora</span>
        <span className="mt-1.5 text-[0.55rem] leading-none font-medium tracking-[0.34em] text-almond-200 uppercase">Airline Ticketing</span>
      </span>
    </span>
  );
}
