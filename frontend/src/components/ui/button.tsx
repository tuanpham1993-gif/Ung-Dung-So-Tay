import type { ButtonHTMLAttributes } from "react";

type ButtonVariant = "primary" | "secondary" | "ghost";

const variants: Record<ButtonVariant, string> = {
  primary: "bg-teal-700 text-white shadow-[0_10px_24px_rgba(15,118,110,0.20)] hover:bg-teal-800 active:bg-teal-900",
  secondary: "border border-teal-200 bg-white text-teal-800 hover:bg-teal-50 active:bg-teal-100",
  ghost: "bg-transparent text-teal-800 hover:bg-teal-50 active:bg-teal-100",
};

export function buttonClassName(variant: ButtonVariant = "primary", className = "") {
  return `inline-flex min-h-12 items-center justify-center gap-2 rounded-2xl px-5 text-base font-bold transition disabled:cursor-not-allowed disabled:opacity-55 ${variants[variant]} ${className}`;
}

export function Button({ variant = "primary", className = "", type = "button", ...props }: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: ButtonVariant }) {
  return <button type={type} className={buttonClassName(variant, className)} {...props} />;
}
