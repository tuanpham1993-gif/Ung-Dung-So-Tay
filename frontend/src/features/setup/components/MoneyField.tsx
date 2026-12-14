"use client";

// Ô nhập số tiền (đồng): chỉ nhận chữ số, hiện lại dạng 2.000.000đ để người lớn tuổi dễ kiểm tra.
import { formatVnd } from "@/lib/money";

type Props = {
  label: string;
  value: string;
  onChange: (digits: string) => void;
  hint?: string;
  placeholder?: string;
};

export function MoneyField({ label, value, onChange, hint, placeholder }: Props) {
  return (
    <div className="field">
      <label className="field-label">
        {label}
        <input
          className="input"
          style={{ display: "block", width: "100%", marginTop: "0.25rem" }}
          inputMode="numeric"
          value={value}
          placeholder={placeholder}
          onChange={(e) => onChange(e.target.value.replace(/\D/g, ""))}
        />
      </label>
      <p className="field-hint">{value ? formatVnd(Number(value)) : hint}</p>
    </div>
  );
}
