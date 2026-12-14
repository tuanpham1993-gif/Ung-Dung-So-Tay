"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";
import { Button } from "../ui/button";
import { Icon } from "../ui/icons";
import { TextField } from "../ui/text-field";

export function LoginForm() {
  const router = useRouter();
  const [identity, setIdentity] = useState("");
  const [password, setPassword] = useState("");
  const [remember, setRemember] = useState(true);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!identity.trim() || !password) {
      setError("Bạn vui lòng nhập đủ tài khoản và mật khẩu.");
      return;
    }
    setError("");
    setSubmitting(true);
    window.setTimeout(() => {
      window.scrollTo(0, 0);
      router.push(identity.toLowerCase().includes("p3") ? "/doi-mat-khau" : "/chu-nha");
    }, 450);
  }

  function fillDemoAccount(role: "owner" | "tenant") {
    setIdentity(role === "owner" ? "co.lan@example.com" : "p3.tra");
    setPassword("Demo@123");
    setError("");
  }

  return (
    <form onSubmit={submit} noValidate>
      <div className="grid gap-5">
        <TextField
          name="identity"
          label="Số điện thoại hoặc email"
          icon="user"
          autoComplete="username"
          inputMode="email"
          placeholder="Ví dụ: 0901 234 567"
          value={identity}
          onChange={(event) => setIdentity(event.target.value)}
        />
        <TextField
          name="password"
          label="Mật khẩu"
          icon="lock"
          type="password"
          autoComplete="current-password"
          placeholder="Nhập mật khẩu"
          value={password}
          onChange={(event) => setPassword(event.target.value)}
          error={error}
        />
      </div>

      <div className="my-5 flex min-h-11 items-center justify-between gap-3">
        <label className="flex min-h-11 cursor-pointer items-center gap-3 text-base text-slate-600">
          <input className="h-5 w-5 rounded border-slate-300 accent-teal-700" type="checkbox" checked={remember} onChange={(event) => setRemember(event.target.checked)} />
          Ghi nhớ đăng nhập
        </label>
        <button type="button" className="min-h-11 text-base font-semibold text-teal-700 hover:text-teal-900">Quên mật khẩu?</button>
      </div>

      <Button type="submit" className="w-full" disabled={submitting}>
        {submitting ? "Đang đăng nhập..." : "Đăng nhập"}
      </Button>

      <div className="my-6 flex items-center gap-3 text-sm text-slate-400 before:h-px before:flex-1 before:bg-slate-200 after:h-px after:flex-1 after:bg-slate-200">Dùng thử nhanh</div>

      <div className="grid grid-cols-2 gap-3">
        <button type="button" onClick={() => fillDemoAccount("owner")} className="flex min-h-14 items-center gap-3 rounded-2xl border border-slate-200 bg-slate-50 px-3 text-left transition hover:border-teal-200 hover:bg-teal-50">
          <span className="grid h-9 w-9 shrink-0 place-items-center rounded-xl bg-teal-100 text-teal-800"><Icon name="building" className="h-5 w-5" /></span>
          <span className="min-w-0"><strong className="block text-sm text-slate-800">Chủ nhà</strong><small className="block truncate text-xs text-slate-500">Cô Lan</small></span>
        </button>
        <button type="button" onClick={() => fillDemoAccount("tenant")} className="flex min-h-14 items-center gap-3 rounded-2xl border border-slate-200 bg-slate-50 px-3 text-left transition hover:border-teal-200 hover:bg-teal-50">
          <span className="grid h-9 w-9 shrink-0 place-items-center rounded-xl bg-amber-100 text-amber-800"><Icon name="key" className="h-5 w-5" /></span>
          <span className="min-w-0"><strong className="block text-sm text-slate-800">Người thuê</strong><small className="block truncate text-xs text-slate-500">Phòng P3</small></span>
        </button>
      </div>

      <p className="mt-6 text-center text-base text-slate-600">
        Chưa có tài khoản? <Link className="inline-flex min-h-11 items-center font-bold text-teal-700" href="#">Tạo hộ mới</Link>
      </p>
    </form>
  );
}
