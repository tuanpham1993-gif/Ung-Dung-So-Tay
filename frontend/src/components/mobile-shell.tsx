import Link from "next/link";
import type { ReactNode } from "react";
import { Icon, type IconName } from "@/components/ui/icons";

type NavKey = "home" | "invoice" | "payment" | "notice" | "package";

const ownerNav: { key: NavKey; href: string; label: string; icon: IconName }[] = [
  { key: "home", href: "/chu-nha", label: "Tổng quan", icon: "house" },
  { key: "invoice", href: "/chu-nha/hoa-don", label: "Hóa đơn", icon: "receipt" },
  { key: "payment", href: "/chu-nha/thanh-toan", label: "Thu tiền", icon: "wallet" },
  { key: "notice", href: "/chu-nha/thong-bao", label: "Nhắc nợ", icon: "bell" },
  { key: "package", href: "/chu-nha/goi", label: "Gói", icon: "package" },
];

const tenantNav: { key: NavKey; href: string; label: string; icon: IconName }[] = [
  { key: "home", href: "/nguoi-thue", label: "Trang chủ", icon: "house" },
  { key: "invoice", href: "/nguoi-thue/hoa-don", label: "Hóa đơn", icon: "receipt" },
  { key: "payment", href: "/nguoi-thue/hoa-don", label: "Thanh toán", icon: "qr" },
  { key: "notice", href: "/nguoi-thue", label: "Thông báo", icon: "bell" },
];

export function MobileShell({
  children,
  active = "home",
  role = "owner",
  title,
  backHref,
  headerAction,
}: {
  children: ReactNode;
  active?: NavKey;
  role?: "owner" | "tenant";
  title?: string;
  backHref?: string;
  headerAction?: ReactNode;
}) {
  const nav = role === "owner" ? ownerNav : tenantNav;
  return (
    <div className="mobile-page mx-auto w-full max-w-[480px] overflow-hidden bg-[#f7f9fc] shadow-[0_0_50px_rgba(25,56,94,0.10)]">
      {title ? (
        <header className="sticky top-0 z-30 flex min-h-16 items-center border-b border-slate-100 bg-white/95 px-4 backdrop-blur">
          {backHref ? (
            <Link aria-label="Quay lại" href={backHref} className="grid h-11 w-11 place-items-center rounded-full text-slate-700 active:bg-slate-100">
              <Icon name="arrow-left" className="h-6 w-6" />
            </Link>
          ) : <span className="w-11" />}
          <h1 className="flex-1 text-center text-lg font-bold text-slate-900">{title}</h1>
          <div className="flex w-11 justify-end">{headerAction}</div>
        </header>
      ) : null}
      <main className="min-h-[calc(100dvh-5rem)] pb-28">{children}</main>
      <nav aria-label="Điều hướng chính" className="safe-bottom fixed inset-x-0 bottom-0 z-40 mx-auto flex max-w-[480px] border-t border-slate-200 bg-white/96 px-1 pt-2 shadow-[0_-8px_30px_rgba(19,55,98,0.08)] backdrop-blur">
        {nav.map((item) => {
          const isActive = item.key === active;
          return (
            <Link key={item.label} href={item.href} className={`flex min-h-14 min-w-0 flex-1 flex-col items-center justify-center gap-1 rounded-2xl px-1 text-[11px] font-semibold transition ${isActive ? "text-zalo" : "text-slate-500 active:bg-slate-100"}`}>
              <span className={`grid h-7 min-w-10 place-items-center rounded-full ${isActive ? "bg-zalo-soft" : ""}`}>
                <Icon name={item.icon} className="h-5 w-5" />
              </span>
              <span className="truncate">{item.label}</span>
            </Link>
          );
        })}
      </nav>
    </div>
  );
}

export function StatusPill({ tone = "blue", children }: { tone?: "blue" | "green" | "amber" | "red" | "gray"; children: ReactNode }) {
  const styles = {
    blue: "bg-blue-50 text-blue-700",
    green: "bg-emerald-50 text-emerald-700",
    amber: "bg-amber-50 text-amber-700",
    red: "bg-red-50 text-red-700",
    gray: "bg-slate-100 text-slate-600",
  };
  return <span className={`inline-flex min-h-7 items-center rounded-full px-2.5 text-xs font-semibold ${styles[tone]}`}>{children}</span>;
}

export function SectionTitle({ title, action }: { title: string; action?: ReactNode }) {
  return <div className="mb-3 flex min-h-8 items-center justify-between gap-3"><h2 className="text-lg font-bold text-slate-900">{title}</h2>{action}</div>;
}
