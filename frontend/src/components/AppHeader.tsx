"use client";

// Thanh đầu trang cho người đã đăng nhập (F13): logo về trang chính, nút hiệu ứng, đăng xuất.
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { BrandMark } from "@/components/brand-mark";
import { Icon } from "@/components/ui/icons";
import { EffectsToggle } from "@/features/effects/components/EffectsToggle";
import { logout } from "@/lib/auth";

export function AppHeader({ homeHref }: { homeHref: string }) {
  const router = useRouter();
  const [pending, setPending] = useState(false);

  async function onLogout() {
    setPending(true);
    try {
      await logout();
    } catch {
      // Máy chủ lỗi hoặc mất mạng: token trên máy đã xóa trong logout(), vẫn cho ra trang đăng nhập.
    }
    router.replace("/dang-nhap");
  }

  return (
    <header className="safe-top sticky top-0 z-20 border-b border-line bg-background/90 backdrop-blur">
      <div className="mx-auto flex w-full max-w-[30rem] items-center gap-1 px-3 py-2">
        <Link href={homeHref} aria-label="Về trang chính" className="mr-auto rounded-xl">
          <BrandMark compact />
        </Link>
        <EffectsToggle />
        <button type="button" className="icon-btn" aria-label="Đăng xuất" title="Đăng xuất" disabled={pending} onClick={onLogout}>
          <Icon name="log-out" />
        </button>
      </div>
    </header>
  );
}
