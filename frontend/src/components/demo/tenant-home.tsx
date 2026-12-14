import Link from "next/link";
import { MobileShell, StatusPill } from "@/components/mobile-shell";
import { Icon } from "@/components/ui/icons";
import { formatVnd } from "@/lib/money";

export function TenantHome() {
  return (
    <MobileShell role="tenant" active="home">
      <div className="bg-white px-5 pb-6 pt-8">
        <div className="flex items-start justify-between gap-4">
          <div><p className="text-sm text-slate-500">Xin chào,</p><h1 className="mt-1 text-2xl font-bold text-slate-900">Chị Lan · Phòng P3</h1><p className="mt-1 text-sm text-slate-500">Nhà mình · Tầng 1</p></div>
          <span className="grid h-12 w-12 place-items-center rounded-full bg-zalo-soft font-bold text-zalo">CL</span>
        </div>
      </div>

      <div className="px-4 py-5">
        <p className="mb-4 text-base font-semibold text-slate-700">Bạn muốn mở sổ nào?</p>
        <Link href="/nguoi-thue/hoa-don" className="block rounded-[28px] bg-gradient-to-br from-zalo to-[#439fff] p-5 text-white shadow-[0_16px_35px_rgba(0,104,255,0.24)]">
          <div className="flex items-start justify-between"><span className="grid h-12 w-12 place-items-center rounded-2xl bg-white/18"><Icon name="receipt" className="h-6 w-6" /></span><Icon name="chevron-right" className="mt-2 h-6 w-6" /></div>
          <h2 className="mt-5 text-xl font-bold">1. Sổ tiền phòng trọ</h2>
          <div className="mt-3 flex items-end justify-between gap-3"><div><p className="text-sm text-blue-100">Hóa đơn tháng 12</p><strong className="text-2xl">{formatVnd(2_622_000)}</strong></div><StatusPill tone="red">Chưa thanh toán</StatusPill></div>
        </Link>

        <div className="mt-4 rounded-[28px] border border-slate-200 bg-white p-5 card-shadow">
          <div className="flex items-start justify-between"><span className="grid h-12 w-12 place-items-center rounded-2xl bg-violet-50 text-violet-600"><Icon name="wallet" className="h-6 w-6" /></span><StatusPill tone="gray">Anh Tuấn phụ trách</StatusPill></div>
          <h2 className="mt-5 text-xl font-bold text-slate-900">2. Sổ chi tiêu cá nhân</h2>
          <p className="mt-2 text-sm leading-6 text-slate-500">Theo dõi ăn uống, đi chợ và các khoản riêng. Màn này đang chờ module FR-EXP.</p>
        </div>

        <section className="mt-6 rounded-2xl bg-white p-4 card-shadow">
          <div className="flex items-center gap-3"><span className="grid h-11 w-11 place-items-center rounded-2xl bg-amber-50 text-amber-600"><Icon name="bell" className="h-5 w-5" /></span><div className="min-w-0 flex-1"><strong className="block">Nhắc thanh toán</strong><span className="text-sm text-slate-500">Hạn đóng 05/01/2027</span></div><Icon name="chevron-right" className="h-5 w-5 text-slate-400" /></div>
        </section>

        <Link href="/chu-nha" className="mt-6 flex min-h-12 items-center justify-center rounded-2xl border border-blue-200 bg-white text-base font-semibold text-zalo">Chuyển sang demo chủ nhà</Link>
      </div>
    </MobileShell>
  );
}
