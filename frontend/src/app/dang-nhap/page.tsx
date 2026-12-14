"use client";

// Đăng nhập (FR-AUTH-02): tên đăng nhập, số điện thoại hoặc email + mật khẩu.
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { FormField } from "@/components/FormField";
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
    <main className="flex flex-1 items-center bg-gradient-to-b from-teal-50 via-white to-white px-4 py-10">
      <div className="mx-auto w-full max-w-md rounded-2xl border border-teal-100 bg-white p-6 shadow-md">
      <p className="text-base font-medium text-teal-700">📒 Sổ tay tài chính gia đình</p>
      <h1 className="mt-1 text-2xl font-bold text-teal-900">Đăng nhập</h1>
      <form onSubmit={onSubmit} className="mt-6 flex flex-col gap-4">
        <FormField
          label="Tên đăng nhập, số điện thoại hoặc email"
          name="login"
          autoComplete="username"
          autoCapitalize="none"
          required
        />
        <FormField label="Mật khẩu" name="password" type="password" autoComplete="current-password" required />
        {error ? (
          <p role="alert" className="rounded-lg bg-red-50 p-3 text-base text-red-800">
            {error}
          </p>
        ) : null}
        <SubmitButton pending={pending}>Đăng nhập</SubmitButton>
      </form>
      <p className="mt-6 text-base">
        Chưa có tài khoản?{" "}
        <Link href="/dang-ky" className="font-medium text-teal-700 underline">
          Đăng ký cho chủ nhà
        </Link>
      </p>
      </div>
    </main>
  );
}
