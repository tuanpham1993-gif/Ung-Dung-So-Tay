import type { ButtonHTMLAttributes } from "react";

type ButtonVariant = "primary" | "secondary" | "ghost";

const variants: Record<ButtonVariant, string> = {
  primary: "bg-zalo text-white shadow-[0_10px_24px_rgba(0,104,255,0.22)] hover:bg-zalo-dark active:bg-blue-800",
  secondary: "border border-blue-200 bg-white text-zalo hover:bg-blue-50 active:bg-blue-100",
  ghost: "bg-transparent text-zalo hover:bg-blue-50 active:bg-blue-100",
};

export function buttonClassName(variant: ButtonVariant = "primary", className = "") {
  return `inline-flex min-h-12 items-center justify-center gap-2 rounded-2xl px-5 text-base font-bold transition disabled:cursor-not-allowed disabled:opacity-55 ${variants[variant]} ${className}`;
}

export function Button({ variant = "primary", className = "", type = "button", ...props }: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: ButtonVariant }) {
  return <button type={type} className={buttonClassName(variant, className)} {...props} />;
}
