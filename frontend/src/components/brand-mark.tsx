// Logo chữ kèm biểu tượng ngôi nhà (F13). Màu lấy từ tokens.css; bản Canva sẽ thay hình ở bước làm bộ nhận diện.
export function LogoHouse({ className = "" }: { className?: string }) {
  return (
    <svg viewBox="0 0 48 48" aria-hidden="true" className={className}>
      <rect width="48" height="48" rx="14" fill="var(--brand)" />
      {/* Mái nhà và thân nhà */}
      <path d="M10 22.5 24 11l14 11.5" fill="none" stroke="var(--on-brand)" strokeWidth="3.2" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M14.5 20.5V36a1.5 1.5 0 0 0 1.5 1.5h16a1.5 1.5 0 0 0 1.5-1.5V20.5" fill="none" stroke="var(--on-brand)" strokeWidth="3.2" strokeLinejoin="round" />
      {/* Dòng sổ tay trong nhà */}
      <path d="M19.5 26h9M19.5 31h6" stroke="var(--on-brand)" strokeWidth="2.6" strokeLinecap="round" />
      {/* Ống khói màu nhấn */}
      <circle cx="33" cy="12.5" r="3.2" fill="var(--accent)" />
    </svg>
  );
}

export function BrandMark({ compact = false }: { compact?: boolean }) {
  return (
    <span className="inline-flex items-center gap-3">
      <LogoHouse className={compact ? "h-11 w-11" : "h-14 w-14"} />
      <span className="flex flex-col leading-tight">
        <span className={`${compact ? "text-sm" : "text-base"} font-medium text-muted`}>Sổ tay</span>
        <span className={`${compact ? "text-lg" : "text-xl"} font-bold tracking-tight text-brand-dark`}>Nhà mình</span>
      </span>
    </span>
  );
}
