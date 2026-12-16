"use client";

// Chủ nhà đăng ký hộ bằng số điện thoại hoặc email + mật khẩu (FR-AUTH-01).
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { BackButton } from "@/components/BackButton";
import { FormField } from "@/components/FormField";
import { PasswordField } from "@/components/PasswordField";
import { SubmitButton } from "@/components/SubmitButton";
import { ApiError } from "@/lib/api";
import { register } from "@/lib/auth";
import { focusFirstError, requireFields, type Errors } from "@/lib/validate";

const MIN_LENGTH = 8;

export default function DangKyPage() {
  const router = useRouter();
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);
  const [errors, setErrors] = useState<Errors>({});

  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    const phone = String(form.get("phone")).trim();
    const email = String(form.get("email")).trim();
    const password = String(form.get("password"));
    const confirm = String(form.get("confirm"));
    const found = requireFields(
      { household_name: String(form.get("household_name")), display_name: String(form.get("display_name")), password, confirm },
      { household_name: "tên nhà", display_name: "tên của bạn", password: "mật khẩu", confirm: "lại mật khẩu" },
    );
    if (!phone && !email) {
      found.phone = "Cần nhập số điện thoại hoặc email";
      found.email = "Cần nhập số điện thoại hoặc email";
    }
    if (password && password.length < MIN_LENGTH) found.password = `Mật khẩu cần ít nhất ${MIN_LENGTH} ký tự`;
    if (password && confirm && password !== confirm) found.confirm = "Nhập lại mật khẩu chưa khớp";
    setErrors(found);
    if (Object.keys(found).length > 0) return focusFirstError();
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
    <main className="page-bg flex flex-1 items-center px-4 py-10">
      <div className="card mx-auto w-full max-w-md">
      <div className="-ml-2 mb-2">
        <BackButton href="/dang-nhap" />
      </div>
      <p className="brand-label">📒 Sổ tay tài chính gia đình</p>
      <h1 className="page-title mt-1">Đăng ký cho chủ nhà</h1>
      <form onSubmit={onSubmit} noValidate className="stack mt-6">
        <p className="form-legend">Ô có dấu <span className="req">*</span> là bắt buộc. Số điện thoại và email: cần nhập ít nhất một trong hai.</p>
        <FormField label="Tên nhà (ví dụ: Nhà trọ Hai Bà Trưng)" name="household_name" required error={errors.household_name} />
        <FormField label="Tên của bạn" name="display_name" autoComplete="name" required error={errors.display_name} />
        <FormField label="Số điện thoại" name="phone" type="tel" autoComplete="tel" inputMode="tel" error={errors.phone} />
        <FormField
          label="Email"
          name="email"
          type="email"
          autoComplete="email"
          error={errors.email}
          hint="Cần nhập số điện thoại hoặc email, dùng để đăng nhập"
        />
        <PasswordField
          label="Mật khẩu"
          name="password"
          autoComplete="new-password"
          hint={`Ít nhất ${MIN_LENGTH} ký tự`}
          required
          error={errors.password}
        />
        <PasswordField label="Nhập lại mật khẩu" name="confirm" autoComplete="new-password" required error={errors.confirm} />
        {error ? (
          <p role="alert" className="alert-error">
            {error}
          </p>
        ) : null}
        <SubmitButton pending={pending}>Đăng ký</SubmitButton>
      </form>
      <p className="mt-6 text-base">
        Đã có tài khoản?{" "}
        <Link href="/dang-nhap" className="font-medium underline" style={{ color: "var(--brand)" }}>
          Đăng nhập
        </Link>
      </p>
      </div>
    </main>
  );
}
