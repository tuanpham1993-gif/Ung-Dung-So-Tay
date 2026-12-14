"use client";

// Đăng nhập (FR-AUTH-02): tên đăng nhập, số điện thoại hoặc email + mật khẩu.
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { AuthShell } from "@/components/auth/auth-shell";
import { FormField } from "@/components/FormField";
import { PasswordField } from "@/components/PasswordField";
import { SubmitButton } from "@/components/SubmitButton";
import { ApiError } from "@/lib/api";
import { getMe, homePathFor, login } from "@/lib/auth";

export default function DangNhapPage() {
  const router = useRouter();
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);

  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    setPending(true);
    setError("");
    try {
      const tokens = await login(String(form.get("login")), String(form.get("password")));
      if (tokens.must_change_password) {
        router.replace("/doi-mat-khau");
        return;
      }
      router.replace(homePathFor(await getMe()));
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Không kết nối được máy chủ, vui lòng thử lại");
      setPending(false);
    }
  }

  return (
    <AuthShell
      backHref="/"
      eyebrow="Chào mừng trở lại"
      title="Quản lý nhà mình nhẹ tênh"
      description="Đăng nhập để xem tiền phòng, hóa đơn và chi tiêu gia đình trong một nơi."
    >
      <form onSubmit={onSubmit} className="stack mt-6">
        <FormField
          label="Tên đăng nhập, số điện thoại hoặc email"
          name="login"
          autoComplete="username"
          autoCapitalize="none"
          required
        />
        <PasswordField label="Mật khẩu" name="password" autoComplete="current-password" required />
        {error ? (
          <p role="alert" className="alert-error">
            {error}
          </p>
        ) : null}
        <SubmitButton pending={pending}>Đăng nhập</SubmitButton>
      </form>
      <p className="mt-6 text-base">
        Chưa có tài khoản?{" "}
        <Link href="/dang-ky" className="font-semibold text-zalo underline">
          Đăng ký cho chủ nhà
        </Link>
      </p>
    </AuthShell>
  );
}
