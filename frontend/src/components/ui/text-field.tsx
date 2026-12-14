"use client";

import { forwardRef, useState, type InputHTMLAttributes } from "react";
import { Icon, type IconName } from "./icons";

type TextFieldProps = InputHTMLAttributes<HTMLInputElement> & {
  label: string;
  icon?: IconName;
  error?: string;
  hint?: string;
};

export const TextField = forwardRef<HTMLInputElement, TextFieldProps>(function TextField(
  { label, icon, error, hint, id, type = "text", className = "", ...props },
  ref,
) {
  const [visible, setVisible] = useState(false);
  const isPassword = type === "password";
  const inputId = id ?? props.name;

  return (
    <label className={`block min-w-0 w-full ${className}`} htmlFor={inputId}>
      <span className="mb-2 block text-base font-semibold text-slate-800">{label}</span>
      <span className={`flex min-h-14 min-w-0 w-full items-center gap-3 rounded-2xl border bg-white px-4 transition focus-within:border-teal-600 focus-within:ring-4 focus-within:ring-teal-700/10 ${error ? "border-rose-400" : "border-slate-200"}`}>
        {icon ? <Icon name={icon} className="h-5 w-5 shrink-0 text-slate-400" /> : null}
        <input
          ref={ref}
          id={inputId}
          type={isPassword && visible ? "text" : type}
          className="min-w-0 flex-1 bg-transparent py-3 text-base text-slate-900 outline-none placeholder:text-slate-400"
          {...props}
        />
        {isPassword ? (
          <button
            type="button"
            onClick={() => setVisible((current) => !current)}
            className="-mr-2 grid min-h-11 min-w-11 place-items-center rounded-xl text-slate-500 hover:bg-slate-100"
            aria-label={visible ? "Ẩn mật khẩu" : "Hiện mật khẩu"}
          >
            <Icon name={visible ? "eye-off" : "eye"} className="h-5 w-5" />
          </button>
        ) : null}
      </span>
      {error ? <span className="mt-2 block text-sm font-medium text-rose-600">{error}</span> : null}
      {!error && hint ? <span className="mt-2 block text-sm text-slate-500">{hint}</span> : null}
    </label>
  );
});
