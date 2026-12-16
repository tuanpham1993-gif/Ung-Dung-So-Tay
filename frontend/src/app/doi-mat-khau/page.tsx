"use client";

// Đổi mật khẩu, bắt buộc ở lần đăng nhập đầu của tài khoản được cấp (FR-AUTH-04).
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { AuthShell } from "@/components/auth/auth-shell";
import { PasswordField } from "@/components/PasswordField";
import { SubmitButton } from "@/components/SubmitButton";
import { ApiError } from "@/lib/api";
import { changePassword, getMe, homePathFor } from "@/lib/auth";
import { getAccessToken } from "@/lib/auth-storage";
import { focusFirstError, requireFields, type Errors } from "@/lib/validate";

const MIN_LENGTH = 8;

export default function DoiMatKhauPage() {
  const router = useRouter();
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);
  const [errors, setErrors] = useState<Errors>({});

  useEffect(() => {
    if (!getAccessToken()) router.replace("/dang-nhap");
  }, [router]);

  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    const current = String(form.get("current"));
    const next = String(form.get("next"));
    const confirm = String(form.get("confirm"));
    const found = requireFields({ current, next, confirm }, { current: "mật khẩu hiện tại", next: "mật khẩu mới", confirm: "lại mật khẩu mới" });
    if (next && next.length < MIN_LENGTH) found.next = `Mật khẩu mới cần ít nhất ${MIN_LENGTH} ký tự`;
    if (next && confirm && next !== confirm) found.confirm = "Nhập lại mật khẩu mới chưa khớp";
    setErrors(found);
    if (Object.keys(found).length > 0) return focusFirstError();
    setPending(true);
    setError("");
    try {
      await changePassword(current, next);
      router.replace(homePathFor(await getMe()));
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) return router.replace("/dang-nhap");
      setError(err instanceof ApiError ? err.message : "Không kết nối được máy chủ, vui lòng thử lại");
      setPending(false);
    }
  }

  return (
    <AuthShell
      formTitle="Đổi mật khẩu"
      eyebrow="Bước bảo mật"
      title="Tạo mật khẩu của bạn"
      description="Hãy đặt mật khẩu riêng trước khi tiếp tục sử dụng ứng dụng."
    >
      <form onSubmit={onSubmit} noValidate className="stack mt-4">
        <p className="form-legend">Ô có dấu <span className="req">*</span> là bắt buộc.</p>
        <PasswordField label="Mật khẩu hiện tại (mật khẩu tạm)" name="current" autoComplete="current-password" icon="key" required error={errors.current} />
        <PasswordField
          label="Mật khẩu mới"
          name="next"
          autoComplete="new-password"
          icon="lock"
          hint={`Ít nhất ${MIN_LENGTH} ký tự`}
          required
          error={errors.next}
        />
        <PasswordField label="Nhập lại mật khẩu mới" name="confirm" autoComplete="new-password" icon="lock" required error={errors.confirm} />
        {error ? (
          <p role="alert" className="alert-error">
            {error}
          </p>
        ) : null}
        <SubmitButton pending={pending}>Đổi mật khẩu</SubmitButton>
      </form>
    </AuthShell>
  );
}
