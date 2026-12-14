import type { ReactNode } from "react";
import { BrandMark } from "../brand-mark";
import { Icon } from "../ui/icons";

export function AuthShell({ children, eyebrow, title, description }: { children: ReactNode; eyebrow: string; title: string; description: string }) {
  return (
    <main className="auth-page relative isolate flex min-h-dvh w-full justify-center overflow-hidden bg-[#f5f7f2] px-4 pb-[max(24px,env(safe-area-inset-bottom))] pt-[max(24px,env(safe-area-inset-top))]">
      <div className="pointer-events-none absolute -right-24 -top-24 h-72 w-72 rounded-full bg-teal-100/70 blur-2xl" />
      <div className="pointer-events-none absolute -bottom-32 -left-28 h-80 w-80 rounded-full bg-amber-100/65 blur-3xl" />

      <div className="relative flex min-w-0 w-full max-w-[440px] flex-col">
        <header className="mb-8 flex items-center justify-between">
          <BrandMark compact />
          <span className="inline-flex min-h-10 items-center gap-2 rounded-full border border-teal-100 bg-white/85 px-3 text-sm font-semibold text-teal-800 shadow-sm backdrop-blur">
            <Icon name="shield" className="h-4 w-4" />
            Bảo mật
          </span>
        </header>

        <section className="mb-6">
          <p className="mb-2 text-sm font-bold uppercase tracking-[0.16em] text-teal-700">{eyebrow}</p>
          <h1 className="text-[30px] font-bold leading-tight tracking-[-0.035em] text-slate-900">{title}</h1>
          <p className="mt-3 text-base leading-7 text-slate-600">{description}</p>
        </section>

        <section className="min-w-0 rounded-[28px] border border-white/80 bg-white/95 p-5 shadow-[0_20px_70px_rgba(24,67,61,0.10)] backdrop-blur sm:p-6">
          {children}
        </section>

        <footer className="mt-auto pt-8 text-center text-sm leading-6 text-slate-500">
          Dữ liệu được bảo vệ và chỉ hiển thị đúng vai trò của bạn.
        </footer>
      </div>
    </main>
  );
}
