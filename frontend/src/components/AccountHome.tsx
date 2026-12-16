"use client";

// Trang chính tối giản cho người thuê và quản trị khi phần việc riêng chưa làm (F09, F12):
// chỉ có chức năng thật (lời chào theo tài khoản, đổi mật khẩu), không có dữ liệu giả.
import Link from "next/link";
import { useEffect, useState } from "react";

import { Icon } from "@/components/ui/icons";
import { SeasonGreeting } from "@/features/effects/components/SeasonGreeting";
import { getMe } from "@/lib/auth";

export function AccountHome({ note }: { note: string }) {
  const [name, setName] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    getMe()
      .then((me) => !cancelled && setName(me.display_name))
      .catch(() => undefined); // RoleGuard đã xử lý lỗi đăng nhập; ở đây thiếu tên thì chào chung.
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <main className="container-narrow stack">
      <SeasonGreeting />
      <h1 className="page-title">{name ? `Chào ${name}` : "Xin chào"}</h1>
      <p className="text-muted">{note}</p>
      <Link href="/doi-mat-khau" className="card flex min-h-16 items-center gap-4">
        <span className="icon-tile">
          <Icon name="key" />
        </span>
        <span className="flex-1 font-semibold">Đổi mật khẩu</span>
        <Icon name="chevron-right" className="h-5 w-5 text-muted" />
      </Link>
    </main>
  );
}
