// Ô nhập có nhãn, chữ ≥ 16px, cao ≥ 44px (NFR-03). CSS: src/styles/forms.css.
import type { InputHTMLAttributes } from "react";

type Props = { label: string; hint?: string } & InputHTMLAttributes<HTMLInputElement>;

export function FormField({ label, hint, id, ...rest }: Props) {
  const inputId = id ?? rest.name;
  return (
    <div className="field">
      <label htmlFor={inputId} className="field-label">
        {label}
      </label>
      <input id={inputId} className="input" {...rest} />
      {hint ? <p className="field-hint">{hint}</p> : null}
    </div>
  );
}
