import Link from "next/link";
import { MobileShell, SectionTitle, StatusPill } from "@/components/mobile-shell";
import { Icon, type IconName } from "@/components/ui/icons";
import { formatVnd } from "@/lib/money";

const shortcuts: { href: string; label: string; detail: string; icon: IconName; color: string }[] = [
  { href: "/chu-nha/chi-so", label: "Chốt chỉ số", detail: "Điện, nước", icon: "zap", color: "bg-amber-50 text-amber-600" },
  { href: "/chu-nha/hoa-don", label: "Tạo hóa đơn", detail: "Tháng 12", icon: "receipt", color: "bg-blue-50 text-zalo" },
  { href: "/chu-nha/thanh-toan", label: "Thu tiền", detail: "2 phòng chờ", icon: "wallet", color: "bg-emerald-50 text-emerald-600" },
  { href: "/nguoi-thue", label: "Xem vai trò thuê", detail: "Demo P3", icon: "user", color: "bg-violet-50 text-violet-600" },
];

export function OwnerDashboard() {
  return (
    <MobileShell active="home">
      <div className="bg-gradient-to-br from-[#0068ff] via-[#0878ff] to-[#42a1ff] px-5 pb-24 pt-8 text-white">
        <div className="flex items-start justify-between gap-4">
          <div>
            <p className="text-sm font-medium text-blue-100">Xin chào, cô Lan</p>
            <h1 className="mt-1 text-2xl font-bold">Nhà mình</h1>
            <p className="mt-1 text-sm text-blue-100">4 lầu · 10 phòng · kỳ tháng 12/2026</p>
          </div>
          <Link aria-label="Thông báo" href="/chu-nha/thong-bao" className="relative grid h-12 w-12 place-items-center rounded-2xl bg-white/18 backdrop-blur active:bg-white/25">
            <Icon name="bell" className="h-6 w-6" />
            <span className="absolute right-2 top-2 h-2.5 w-2.5 rounded-full border-2 border-[#1d86ff] bg-red-400" />
          </Link>
        </div>
        <div className="mt-7 grid grid-cols-2 gap-3 rounded-[28px] bg-white/14 p-4 backdrop-blur">
          <div>
            <p className="text-sm text-blue-100">Đã thu</p>
            <strong className="mt-1 block text-xl">{formatVnd(13_073_000)}</strong>
          </div>
          <div className="border-l border-white/20 pl-4">
            <p className="text-sm text-blue-100">Còn phải thu</p>
            <strong className="mt-1 block text-xl">{formatVnd(4_616_000)}</strong>
          </div>
          <div className="col-span-2 h-2 overflow-hidden rounded-full bg-white/20">
            <div className="h-full w-[74%] rounded-full bg-white" />
          </div>
          <p className="col-span-2 text-sm text-blue-50">Đã hoàn thành 74% kỳ thu tháng này</p>
        </div>
      </div>

      <div className="relative -mt-16 px-4">
        <section className="card-shadow rounded-[28px] bg-white p-4">
          <SectionTitle title="Thao tác nhanh" />
          <div className="grid grid-cols-2 gap-3">
            {shortcuts.map((item) => (
              <Link key={item.label} href={item.href} className="min-h-28 rounded-2xl border border-slate-100 p-3 active:bg-slate-50">
                <span className={`grid h-11 w-11 place-items-center rounded-2xl ${item.color}`}><Icon name={item.icon} className="h-6 w-6" /></span>
                <strong className="mt-3 block text-[15px] text-slate-900">{item.label}</strong>
                <span className="text-xs text-slate-500">{item.detail}</span>
              </Link>
            ))}
          </div>
        </section>

        <section className="mt-5">
          <SectionTitle title="Cần xử lý" action={<Link href="/chu-nha/thanh-toan" className="min-h-11 py-2 text-sm font-semibold text-zalo">Xem tất cả</Link>} />
          <Link href="/chu-nha/thanh-toan" className="card-shadow flex min-h-24 items-center gap-3 rounded-2xl bg-white p-4">
            <span className="grid h-12 w-12 shrink-0 place-items-center rounded-2xl bg-red-50 text-red-500"><Icon name="alert-circle" className="h-6 w-6" /></span>
            <span className="min-w-0 flex-1">
              <strong className="block text-base text-slate-900">2 phòng chưa đóng tiền</strong>
              <span className="mt-1 block text-sm text-slate-500">P3 và P5 · còn {formatVnd(4_616_000)}</span>
            </span>
            <Icon name="chevron-right" className="h-5 w-5 text-slate-400" />
          </Link>
        </section>

        <section className="mt-5">
          <SectionTitle title="Trạng thái kỳ thu" />
          <div className="card-shadow rounded-2xl bg-white p-4">
            <div className="flex items-center justify-between gap-3 border-b border-slate-100 pb-4">
              <div><strong className="block text-base">Hóa đơn tháng 12</strong><span className="text-sm text-slate-500">Đã tạo 8/8 phòng cho thuê</span></div>
              <StatusPill tone="green">Hoàn tất</StatusPill>
            </div>
            <div className="flex items-center justify-between gap-3 pt-4">
              <div><strong className="block text-base">Thông báo nhắc nợ</strong><span className="text-sm text-slate-500">Lần gần nhất: hôm qua</span></div>
              <StatusPill>Đã gửi</StatusPill>
            </div>
          </div>
        </section>
      </div>
    </MobileShell>
  );
}
