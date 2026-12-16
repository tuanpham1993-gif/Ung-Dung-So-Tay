import { Icon } from "./ui/icons";

export function BrandMark({ compact = false, light = false }: { compact?: boolean; light?: boolean }) {
  return (
    <div className="flex items-center gap-3">
      <span className={`${compact ? "h-11 w-11 rounded-2xl" : "h-14 w-14 rounded-[20px]"} grid shrink-0 place-items-center ${light ? "bg-white text-zalo" : "bg-zalo text-white"} shadow-[0_10px_28px_rgba(0,104,255,0.25)]`}>
        <Icon name="house" className={compact ? "h-6 w-6" : "h-7 w-7"} />
      </span>
      <span className="flex flex-col leading-tight">
        <strong className={`${compact ? "text-sm" : "text-base"} font-semibold ${light ? "text-white/85" : "text-slate-700"}`}>Sổ tay</strong>
        <strong className={`${compact ? "text-lg" : "text-xl"} font-bold tracking-tight ${light ? "text-white" : "text-zalo"}`}>Nhà mình</strong>
      </span>
    </div>
  );
}
