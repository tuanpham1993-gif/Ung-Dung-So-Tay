"use client";

// Ô chọn từ danh sách sổ xuống (thay ô gõ số): tránh gõ sai, người dùng lớn tuổi chọn một lần là xong.
// Giá trị đã lưu từ trước mà không nằm trong danh sách vẫn hiện, ghi rõ là "đã lưu", để không mất dữ liệu.
import { FieldLabel } from "@/components/FieldLabel";

import type { Choice } from "../lib/cycle-choices";
import styles from "../styles/Setup.module.css";

type Props = {
  label: string;
  value: string;
  onChange: (value: string) => void;
  choices: Choice[];
  hint?: string;
  /** Chữ của lựa chọn "để trống". */
  blankLabel?: string;
  /** Chữ hiện cho giá trị đã lưu từ trước mà không nằm trong danh sách (kèm đơn vị). */
  savedLabel?: (value: string) => string;
  required?: boolean;
};

export function SelectField({
  label,
  value,
  onChange,
  choices,
  hint,
  blankLabel = "Không đặt",
  savedLabel,
  required,
}: Props) {
  const known = value === "" || choices.some((c) => c.value === value);
  return (
    <div className="field">
      <label className="field-label">
        <FieldLabel required={required} optional={!required}>
          {label}
        </FieldLabel>
        <select
          className={styles.select}
          style={{ display: "block", width: "100%", marginTop: "0.25rem" }}
          value={value}
          onChange={(e) => onChange(e.target.value)}
        >
          {!required && <option value="">{blankLabel}</option>}
          {!known && <option value={value}>{(savedLabel ?? ((v: string) => v))(value)} (đã lưu trước đây)</option>}
          {choices.map((c) => (
            <option key={c.value} value={c.value}>
              {c.label}
            </option>
          ))}
        </select>
      </label>
      {hint && <p className="field-hint">{hint}</p>}
    </div>
  );
}
