// Logo chữ kèm biểu tượng ngôi nhà (F13). Màu lấy từ tokens.css; hình chốt 16/12/2026 (ngôi nhà ôm cuốn sổ).
export function LogoHouse({ className = "" }: { className?: string }) {
  // Cùng hình với public/app-icon.svg (biểu tượng PWA); sửa một chỗ thì sửa cả hai.
  return (
    <svg viewBox="0 0 512 512" aria-hidden="true" className={className}>
      <rect width="512" height="512" rx="116" fill="var(--brand)" />
      {/* Đồng xu, cũng là ống khói, màu nhấn */}
      <circle cx="352" cy="138" r="34" fill="var(--accent)" />
      {/* Thân nhà và mái */}
      <path d="M148 236 256 146l108 90v150a26 26 0 0 1-26 26H174a26 26 0 0 1-26-26Z" fill="var(--on-brand)" />
      <path d="M104 262 256 134l152 128" fill="none" stroke="var(--on-brand)" strokeWidth="40" strokeLinecap="round" strokeLinejoin="round" />
      {/* Cuốn sổ mở trong nhà */}
      <path
        d="M256 300c-22-14-48-20-76-20v96c28 0 54 6 76 20 22-14 48-20 76-20v-96c-28 0-54 6-76 20Z"
        fill="var(--brand-soft)"
        stroke="var(--brand)"
        strokeWidth="14"
        strokeLinejoin="round"
      />
      <path d="M256 300v96" stroke="var(--brand)" strokeWidth="12" strokeLinecap="round" />
      <path d="M200 318h30M200 344h30M282 318h30M282 344h22" stroke="var(--brand)" strokeWidth="10" strokeLinecap="round" />
    </svg>
  );
}

export function BrandMark({ compact = false, light = false }: { compact?: boolean; light?: boolean }) {
  // light: đặt trên nền màu thương hiệu (trang đăng nhập), logo có viền trắng, chữ trắng.
  return (
    <span className="inline-flex items-center gap-3">
      <LogoHouse className={`${compact ? "h-11 w-11" : "h-14 w-14"} ${light ? "rounded-[26%] ring-2 ring-white/85" : ""}`} />
      <span className="flex flex-col leading-tight">
        <span className={`${compact ? "text-sm" : "text-base"} font-medium ${light ? "text-white/85" : "text-muted"}`}>
          Sổ tay
        </span>
        <span className={`${compact ? "text-lg" : "text-xl"} font-bold tracking-tight ${light ? "text-white" : "text-brand-dark"}`}>
          Nhà mình
        </span>
      </span>
    </span>
  );
}
