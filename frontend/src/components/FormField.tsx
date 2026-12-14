// Ô nhập có nhãn, chữ ≥ 16px, cao ≥ 44px (NFR-03).
import type { InputHTMLAttributes } from "react";

type Props = { label: string; hint?: string } & InputHTMLAttributes<HTMLInputElement>;

export function FormField({ label, hint, id, ...rest }: Props) {
  const inputId = id ?? rest.name;
  return (
    <div className="flex flex-col gap-1">
      <label htmlFor={inputId} className="text-base font-medium">
        {label}
      </label>
      <input
        id={inputId}
        className="min-h-11 rounded-lg border border-gray-400 px-3 text-base focus:border-teal-700 focus:outline-2 focus:outline-teal-700"
        {...rest}
      />
      {hint ? <p className="text-sm text-gray-600">{hint}</p> : null}
    </div>
  );
}
