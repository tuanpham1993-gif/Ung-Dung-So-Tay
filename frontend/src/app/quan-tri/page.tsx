import Link from "next/link";
import { Icon } from "@/components/ui/icons";
import { formatVnd } from "@/lib/money";

export default function QuanTriPage() {
  return (
    <main className="mx-auto min-h-dvh w-full max-w-5xl bg-[#f7f9fc] p-4 sm:p-8">
      <header className="flex items-center justify-between gap-4"><div><p className="text-sm font-semibold text-zalo">QUẢN TRỊ HỆ THỐNG</p><h1 className="mt-1 text-2xl font-bold">Tổng quan gói dịch vụ</h1></div><Link href="/chu-nha" className="inline-flex min-h-11 items-center rounded-xl border border-blue-200 bg-white px-4 font-semibold text-zalo">Về app demo</Link></header>
      <section className="mt-7 grid gap-4 sm:grid-cols-3">
        {[{ label: "Hộ đang hoạt động", value: "128", icon: "house" as const }, { label: "Đang dùng thử", value: "34", icon: "clock" as const }, { label: "Doanh thu tháng", value: formatVnd(8_712_000), icon: "chart" as const }].map((item) => <article key={item.label} className="rounded-2xl bg-white p-5 card-shadow"><span className="grid h-11 w-11 place-items-center rounded-2xl bg-zalo-soft text-zalo"><Icon name={item.icon} className="h-6 w-6" /></span><strong className="mt-5 block text-2xl">{item.value}</strong><span className="text-sm text-slate-500">{item.label}</span></article>)}
      </section>
      <section className="mt-7 overflow-hidden rounded-2xl bg-white card-shadow"><div className="border-b border-slate-100 p-5"><h2 className="text-lg font-bold">Hộ mới đăng ký</h2></div><div className="divide-y divide-slate-100">{[{ name: "Nhà cô Lan", rooms: 10, plan: "Dùng thử", status: "Còn 18 ngày" }, { name: "Nhà trọ Minh Anh", rooms: 24, plan: "Plus", status: "Đã thanh toán" }, { name: "Nhà chú Bảy", rooms: 6, plan: "Cơ bản", status: "Miễn phí" }].map((row) => <div key={row.name} className="grid grid-cols-[1fr_auto] gap-4 p-5 sm:grid-cols-[1fr_100px_120px_160px] sm:items-center"><div><strong className="block">{row.name}</strong><span className="text-sm text-slate-500 sm:hidden">{row.rooms} phòng</span></div><span className="hidden text-sm sm:block">{row.rooms} phòng</span><span className="text-sm font-semibold text-zalo">{row.plan}</span><button className="col-span-2 min-h-11 rounded-xl bg-blue-50 px-3 text-sm font-semibold text-zalo sm:col-span-1">{row.status}</button></div>)}</div></section>
      <p className="mt-5 text-sm text-slate-500">Dữ liệu minh họa. Quản trị hệ thống không được truy cập sổ chi tiêu của các hộ.</p>
    </main>
  );
}
