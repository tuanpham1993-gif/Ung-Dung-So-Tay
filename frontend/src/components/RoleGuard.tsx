"use client";

// Chốt chặn giao diện theo vai trò. Chỉ là lớp tiện cho người dùng: máy chủ vẫn kiểm tra quyền ở mọi API.
// Token nằm ở localStorage nên phải kiểm tra phía trình duyệt, chưa xác nhận xong thì không hiện nội dung.
import { useRouter } from "next/navigation";
import { useEffect, useState, type ReactNode } from "react";

import { ApiError } from "@/lib/api";
import { getAccessToken } from "@/lib/auth-storage";
import { getMe, homePathFor, type Me } from "@/lib/auth";

export type Area = "chu-nha" | "nguoi-thue" | "quan-tri";

const ALLOWED: Record<Area, (me: Me) => boolean> = {
  "chu-nha": (me) => me.memberships.length > 0,
  "nguoi-thue": (me) => homePathFor(me) === "/nguoi-thue",
  "quan-tri": (me) => me.is_system_admin,
};

type State = "checking" | "ok" | "error";

export function RoleGuard({ area, children }: { area: Area; children: ReactNode }) {
  const router = useRouter();
  const [state, setState] = useState<State>("checking");
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let cancelled = false;
    async function check() {
      if (!getAccessToken()) {
        router.replace("/dang-nhap");
        return;
      }
      try {
        const me = await getMe();
        if (cancelled) return;
        if (me.must_change_password) {
          router.replace("/doi-mat-khau");
        } else if (!ALLOWED[area](me)) {
          router.replace(homePathFor(me));
        } else {
          setState("ok");
        }
      } catch (err) {
        if (cancelled) return;
        if (err instanceof ApiError && err.status === 401) router.replace("/dang-nhap");
        else setState("error");
      }
    }
    void check();
    return () => {
      cancelled = true;
    };
  }, [area, router, attempt]);

  if (state === "ok") return <>{children}</>;
  if (state === "error") {
    return (
      <main className="container-narrow stack flex-1 justify-center">
        <p role="alert" className="alert-error">
          Không kết nối được máy chủ, vui lòng thử lại.
        </p>
        <button
          type="button"
          onClick={() => {
            setState("checking");
            setAttempt((n) => n + 1);
          }}
          className="btn btn-primary"
        >
          Thử lại
        </button>
      </main>
    );
  }
  return (
    <main className="flex flex-1 items-center justify-center p-6">
      <p role="status" className="text-muted">
        Đang kiểm tra đăng nhập...
      </p>
    </main>
  );
}
