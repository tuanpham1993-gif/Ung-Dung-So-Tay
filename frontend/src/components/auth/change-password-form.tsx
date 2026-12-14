"use client";

import { useRouter } from "next/navigation";
import { useMemo, useState, type FormEvent } from "react";
import { Button } from "../ui/button";
import { Icon } from "../ui/icons";
import { TextField } from "../ui/text-field";

export function ChangePasswordForm() {
  const router = useRouter();
  const [password, setPassword] = useState("");
  const [confirmation, setConfirmation] = useState("");
  const [submitted, setSubmitted] = useState(false);
  const rules = useMemo(() => [
    { label: "Ít nhất 8 ký tự", ok: password.length >= 8 },
    { label: "Có chữ hoa và chữ thường", ok: /[a-z]/.test(password) && /[A-Z]/.test(password) },
    { label: "Có ít nhất một số", ok: /\d/.test(password) },
  ], [password]);
  const mismatch = submitted && password !== confirmation ? "Mật khẩu nhập lại chưa khớp." : "";

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSubmitted(true);
    if (rules.every((rule) => rule.ok) && password === confirmation) {
      router.replace("/nguoi-thue");
    }
  }

  return (
    <form onSubmit={submit}>
      <div className="mb-5 flex gap-3 rounded-2xl bg-teal-50 p-4 text-teal-900">
        <span className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-white text-teal-700 shadow-sm"><Icon name="shield" className="h-5 w-5" /></span>
        <p className="text-sm leading-6">Đây là lần đăng nhập đầu tiên. Hãy tạo mật khẩu riêng để bảo vệ thông tin phòng của bạn.</p>
      </div>

      <div className="grid gap-5">
        <TextField name="new-password" label="Mật khẩu mới" icon="lock" type="password" autoComplete="new-password" placeholder="Tạo mật khẩu mới" value={password} onChange={(event) => setPassword(event.target.value)} />
        <ul className="grid gap-2" aria-label="Yêu cầu mật khẩu">
          {rules.map((rule) => <li key={rule.label} className={`flex items-center gap-2 text-sm ${rule.ok ? "text-teal-700" : "text-slate-500"}`}><span className={`grid h-5 w-5 place-items-center rounded-full ${rule.ok ? "bg-teal-100" : "bg-slate-100"}`}><Icon name="check" className="h-3.5 w-3.5" /></span>{rule.label}</li>)}
        </ul>
        <TextField name="confirm-password" label="Nhập lại mật khẩu" icon="lock" type="password" autoComplete="new-password" placeholder="Nhập lại mật khẩu mới" value={confirmation} onChange={(event) => setConfirmation(event.target.value)} error={mismatch} />
      </div>

      <Button type="submit" className="mt-6 w-full">Lưu mật khẩu và tiếp tục</Button>
      <button type="button" onClick={() => router.back()} className="mt-3 flex min-h-12 w-full items-center justify-center gap-2 rounded-2xl text-base font-semibold text-slate-600 hover:bg-slate-50"><Icon name="arrow-left" className="h-5 w-5" /> Quay lại đăng nhập</button>
    </form>
  );
}
