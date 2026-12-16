// Ô nhập có nhãn, chữ ≥ 16px, cao ≥ 44px (NFR-03). CSS: src/styles/forms.css.
// required: hiện dấu * đỏ; optional: ghi "(không bắt buộc)"; error: viền đỏ và dòng báo lỗi dưới ô.
// Không dùng thuộc tính required của trình duyệt (form đặt noValidate) để lỗi hiện đỏ ngay dưới ô.
import type { InputHTMLAttributes } from "react";

import { FieldError, FieldLabel } from "@/components/FieldLabel";
import { Icon, type IconName } from "@/components/ui/icons";

type Props = { label: string; hint?: string; error?: string; optional?: boolean; icon?: IconName } & InputHTMLAttributes<HTMLInputElement>;

export function FormField({ label, hint, error, optional, required, id, icon, ...rest }: Props) {
  const inputId = id ?? rest.name;
  const errorId = `${inputId}-loi`;
  const input = (
    <input
      id={inputId}
      className="input"
      aria-required={required || undefined}
      aria-invalid={error ? true : undefined}
      aria-describedby={error ? errorId : undefined}
      {...rest}
    />
  );
  return (
    <div className="field">
      <label htmlFor={inputId} className="field-label">
        <FieldLabel required={required} optional={optional}>
          {label}
        </FieldLabel>
      </label>
      {icon ? (
        <div className="input-group has-icon">
          <Icon name={icon} className="input-icon" />
          {input}
        </div>
      ) : (
        input
      )}
      <FieldError id={errorId}>{error}</FieldError>
      {hint ? <p className="field-hint">{hint}</p> : null}
    </div>
  );
}
