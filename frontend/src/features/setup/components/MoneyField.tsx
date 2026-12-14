"use client";

// Ô nhập số tiền (đồng): chỉ nhận chữ số, hiện lại dạng 2.000.000đ để người lớn tuổi dễ kiểm tra.
import { FieldError, FieldLabel } from "@/components/FieldLabel";
import { formatVnd } from "@/lib/money";

type Props = {
  label: string;
  value: string;
  onChange: (digits: string) => void;
  hint?: string;
  placeholder?: string;
  required?: boolean;
  optional?: boolean;
  error?: string;
};

export function MoneyField({ label, value, onChange, hint, placeholder, required, optional, error }: Props) {
  return (
    <div className="field">
      <label className="field-label">
        <FieldLabel required={required} optional={optional}>
          {label}
        </FieldLabel>
        <input
          className="input"
          style={{ display: "block", width: "100%", marginTop: "0.25rem" }}
          inputMode="numeric"
          value={value}
          placeholder={placeholder}
          aria-required={required || undefined}
          aria-invalid={error ? true : undefined}
          onChange={(e) => onChange(e.target.value.replace(/\D/g, ""))}
        />
      </label>
      <FieldError>{error}</FieldError>
      <p className="field-hint">{value ? formatVnd(Number(value)) : hint}</p>
    </div>
  );
}
