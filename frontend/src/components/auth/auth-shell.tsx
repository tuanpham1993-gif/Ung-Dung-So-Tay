import type { ReactNode } from "react";

import { EffectsToggle } from "@/features/effects/components/EffectsToggle";

import { BackButton } from "../BackButton";
import { BrandMark } from "../brand-mark";

export function AuthShell({ children, eyebrow, title, description, backHref }: { children: ReactNode; eyebrow: string; title: string; description: string; backHref?: string }) {
  return (
    <main className="page-bg flex min-h-dvh w-full justify-center px-4 pb-[max(24px,env(safe-area-inset-bottom))] pt-[max(16px,env(safe-area-inset-top))]">
      <div className="flex w-full min-w-0 max-w-[440px] flex-col">
        {backHref ? (
          <div className="-ml-2 mb-2">
            <BackButton href={backHref} />
          </div>
        ) : null}
        <header className="mb-8 flex items-center justify-between">
          <BrandMark compact />
          <EffectsToggle />
        </header>

        <section className="mb-6">
          <p className="eyebrow mb-2">{eyebrow}</p>
          <h1 className="text-[1.875rem] font-bold leading-tight tracking-tight">{title}</h1>
          <p className="mt-3 text-muted">{description}</p>
        </section>

        <section className="card min-w-0 p-5 shadow-[var(--shadow-md)] sm:p-6">{children}</section>

        <footer className="mt-auto pt-8 text-center text-muted">Dữ liệu được bảo vệ và chỉ hiển thị đúng vai trò của bạn.</footer>
      </div>
    </main>
  );
}
