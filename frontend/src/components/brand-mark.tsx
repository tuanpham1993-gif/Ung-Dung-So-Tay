import { Icon } from "./ui/icons";

export function BrandMark({ compact = false }: { compact?: boolean }) {
  return (
    <div className="flex items-center gap-3">
      <span className={`${compact ? "h-11 w-11 rounded-2xl" : "h-14 w-14 rounded-[20px]"} grid shrink-0 place-items-center bg-teal-700 text-white shadow-[0_10px_28px_rgba(15,118,110,0.25)]`}>
        <Icon name="house" className={compact ? "h-6 w-6" : "h-7 w-7"} />
      </span>
      <span className="flex flex-col leading-tight">
        <strong className={`${compact ? "text-sm" : "text-base"} font-semibold text-slate-700`}>Sổ tay</strong>
        <strong className={`${compact ? "text-lg" : "text-xl"} font-bold tracking-tight text-teal-800`}>Nhà mình</strong>
      </span>
    </div>
  );
}
