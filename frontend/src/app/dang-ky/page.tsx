"use client";

// Chủ nhà đăng ký hộ bằng số điện thoại hoặc email + mật khẩu (FR-AUTH-01).
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { FormField } from "@/components/FormField";
import { SubmitButton } from "@/components/SubmitButton";
import { ApiError } from "@/lib/api";
import { register } from "@/lib/auth";

const MIN_LENGTH = 8;

export default function DangKyPage() {
  const router = useRouter();
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);

  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    const phone = String(form.get("phone")).trim();
    const email = String(form.get("email")).trim();
    const password = String(form.get("password"));
    if (!phone && !email) return setError("Nhập số điện thoại hoặc email");
    if (password.length < MIN_LENGTH) return setError(`Mật khẩu cần ít nhất ${MIN_LENGTH} ký tự`);
    if (password !== String(form.get("confirm"))) return setError("Nhập lại mật khẩu chưa khớp");
    setPending(true);
    setError("");
    try {
      await register({
        household_name: String(form.get("household_name")).trim(),
        display_name: String(form.get("display_name")).trim(),
        phone: phone || null,
        email: email || null,
        password,
      });
      router.replace("/chu-nha");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Không kết nối được máy chủ, vui lòng thử lại");
      setPending(false);
    }
  }

  return (
    <main className="flex flex-1 items-center bg-gradient-to-b from-teal-50 via-white to-white px-4 py-10">
      <div className="mx-auto w-full max-w-md rounded-2xl border border-teal-100 bg-white p-6 shadow-md">
      <p className="text-base font-medium text-teal-700">📒 Sổ tay tài chính gia đình</p>
      <h1 className="mt-1 text-2xl font-bold text-teal-900">Đăng ký cho chủ nhà</h1>
      <form onSubmit={onSubmit} className="mt-6 flex flex-col gap-4">
        <FormField label="Tên nhà (ví dụ: Nhà trọ Hai Bà Trưng)" name="household_name" required />
        <FormField label="Tên của bạn" name="display_name" autoComplete="name" required />
        <FormField label="Số điện thoại" name="phone" type="tel" autoComplete="tel" inputMode="tel" />
        <FormField
          label="Email"
          name="email"
          type="email"
          autoComplete="email"
          hint="Cần nhập số điện thoại hoặc email, dùng để đăng nhập"
        />
        <FormField
          label="Mật khẩu"
          name="password"
          type="password"
          autoComplete="new-password"
          hint={`Ít nhất ${MIN_LENGTH} ký tự`}
          required
        />
        <FormField label="Nhập lại mật khẩu" name="confirm" type="password" autoComplete="new-password" required />
        {error ? (
          <p role="alert" className="rounded-lg bg-red-50 p-3 text-base text-red-800">
            {error}
          </p>
        ) : null}
        <SubmitButton pending={pending}>Đăng ký</SubmitButton>
      </form>
      <p className="mt-6 text-base">
        Đã có tài khoản?{" "}
        <Link href="/dang-nhap" className="font-medium text-teal-700 underline">
          Đăng nhập
        </Link>
      </p>
      </div>
    </main>
  );
}
