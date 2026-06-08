interface BrandMarkProps {
  size?: number;
  className?: string;
}

/**
 * MacroMind mark: an ascending three-bar glyph inside a rounded navy badge.
 * Reads as both a growth/analytics icon and an abstract "M" — and the
 * teal -> white -> orange bars tie directly to the nutrition/strength duality.
 */
export function BrandMark({ size = 36, className = "" }: BrandMarkProps) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 40 40"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      role="img"
      aria-label="MacroMind"
    >
      <defs>
        <linearGradient id="mm-badge" x1="0" y1="0" x2="40" y2="40" gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#1f3a5f" />
          <stop offset="1" stopColor="#11203a" />
        </linearGradient>
      </defs>
      <rect width="40" height="40" rx="12" fill="url(#mm-badge)" />
      <rect x="9" y="20.5" width="5.2" height="12.5" rx="2.6" fill="#1fb3a3" />
      <rect x="17.4" y="11.5" width="5.2" height="21.5" rx="2.6" fill="#f4f8fc" />
      <rect x="25.8" y="15.5" width="5.2" height="17.5" rx="2.6" fill="#ff8a3d" />
    </svg>
  );
}

interface BrandLockupProps {
  className?: string;
  tagline?: string;
}

export function BrandLockup({ className = "", tagline = "Nutrition + Strength, in sync" }: BrandLockupProps) {
  return (
    <div className={`flex items-center gap-3 ${className}`}>
      <BrandMark size={40} />
      <div>
        <h1 className="text-lg font-display font-semibold text-sidebar-foreground leading-tight tracking-tight">
          Macro<span className="text-[#1fb3a3]">Mind</span>
        </h1>
        <p className="text-xs text-sidebar-foreground/55 mt-0.5">{tagline}</p>
      </div>
    </div>
  );
}
