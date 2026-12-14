"use client";

// Đổi mật khẩu, bắt buộc ở lần đăng nhập đầu của tài khoản được cấp (FR-AUTH-04).
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { FormField } from "@/components/FormField";
import { SubmitButton } from "@/components/SubmitButton";
import { ApiError } from "@/lib/api";
import { changePassword, getMe, homePathFor } from "@/lib/auth";
import { getAccessToken } from "@/lib/auth-storage";

const MIN_LENGTH = 8;

export default function DoiMatKhauPage() {
  const router = useRouter();
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);

  useEffect(() => {
    if (!getAccessToken()) router.replace("/dang-nhap");
  }, [router]);

  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    const current = String(form.get("current"));
    const next = String(form.get("next"));
    if (next.length < MIN_LENGTH) return setError(`Mật khẩu mới cần ít nhất ${MIN_LENGTH} ký tự`);
    if (next !== String(form.get("confirm"))) return setError("Nhập lại mật khẩu mới chưa khớp");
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
    <main className="mx-auto w-full max-w-md p-6">
      <h1 className="text-2xl font-bold">Đổi mật khẩu</h1>
      <p className="mt-2 text-base text-gray-700">Hãy đặt mật khẩu mới của riêng bạn trước khi dùng tiếp.</p>
      <form onSubmit={onSubmit} className="mt-6 flex flex-col gap-4">
        <FormField label="Mật khẩu hiện tại (mật khẩu tạm)" name="current" type="password" autoComplete="current-password" required />
        <FormField
          label="Mật khẩu mới"
          name="next"
          type="password"
          autoComplete="new-password"
          hint={`Ít nhất ${MIN_LENGTH} ký tự`}
          required
        />
        <FormField label="Nhập lại mật khẩu mới" name="confirm" type="password" autoComplete="new-password" required />
        {error ? (
          <p role="alert" className="rounded-lg bg-red-50 p-3 text-base text-red-800">
            {error}
          </p>
        ) : null}
        <SubmitButton pending={pending}>Đổi mật khẩu</SubmitButton>
      </form>
    </main>
  );
}
