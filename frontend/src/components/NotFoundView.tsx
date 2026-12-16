// Nội dung trang 404 dùng chung (F13). Server Component, không có JS phía trình duyệt.
// Dùng cho trang gõ sai địa chỉ và cho trang chưa làm xong (gọi notFound()).
import Link from "next/link";

import { LogoHouse } from "@/components/brand-mark";

export function NotFoundView({ homeHref, homeLabel }: { homeHref: string; homeLabel: string }) {
  return (
    <main className="container-narrow stack flex-1 items-center justify-center py-16 text-center">
      <div className="relative">
        <LogoHouse className="h-20 w-20 opacity-90" />
        <span className="absolute -right-3 -top-2 grid h-9 min-w-9 place-items-center rounded-full bg-accent px-2 text-base font-bold text-foreground">
          ?
        </span>
      </div>
      <p className="eyebrow">Lỗi 404</p>
      <h1 className="page-title">Trang này chưa có</h1>
      <p className="text-muted">
        Có thể địa chỉ bị gõ sai, hoặc phần này đang được làm và sẽ có trong bản sau. Dữ liệu của bạn vẫn an toàn.
      </p>
      <Link href={homeHref} className="btn btn-primary btn-lg btn-block">
        {homeLabel}
      </Link>
    </main>
  );
}
