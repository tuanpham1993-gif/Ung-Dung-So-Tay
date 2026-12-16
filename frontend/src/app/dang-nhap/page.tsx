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
import { focusFirstError, requireFields, type Errors } from "@/lib/validate";

export default function DangNhapPage() {
  const router = useRouter();
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);
  const [errors, setErrors] = useState<Errors>({});

  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    const found = requireFields(
      { login: String(form.get("login")), password: String(form.get("password")) },
      { login: "tên đăng nhập, số điện thoại hoặc email", password: "mật khẩu" },
    );
    setErrors(found);
    if (Object.keys(found).length > 0) return focusFirstError();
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
      formTitle="Đăng nhập"
      eyebrow="Chào mừng trở lại"
      title="Quản lý nhà mình nhẹ tênh"
      description="Đăng nhập để xem tiền phòng, hóa đơn và chi tiêu gia đình trong một nơi."
    >
      <form onSubmit={onSubmit} noValidate className="stack mt-4">
        <p className="form-legend">Ô có dấu <span className="req">*</span> là bắt buộc.</p>
        <FormField
          label="Tên đăng nhập, số điện thoại hoặc email"
          name="login"
          autoComplete="username"
          autoCapitalize="none"
          icon="user"
          required
          error={errors.login}
        />
        <PasswordField label="Mật khẩu" name="password" autoComplete="current-password" icon="lock" required error={errors.password} />
        {error ? (
          <p role="alert" className="alert-error">
            {error}
          </p>
        ) : null}
        <SubmitButton pending={pending}>Đăng nhập</SubmitButton>
      </form>
      <p className="mt-6 text-center text-base">
        Chưa có tài khoản?{" "}
        <Link href="/dang-ky" className="font-semibold text-zalo underline">
          Đăng ký cho chủ nhà
        </Link>
      </p>
    </AuthShell>
  );
}
