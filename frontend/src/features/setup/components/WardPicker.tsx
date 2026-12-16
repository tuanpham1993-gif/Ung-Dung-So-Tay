"use client";

// Ô chọn phường/xã có gõ tìm không dấu (mỗi tỉnh vài chục tới vài trăm phường xã, sổ xuống thường quá dài).
import { useId, useState } from "react";

import { FieldError, FieldLabel } from "@/components/FieldLabel";

import type { AdminUnit } from "../api";
import { fold } from "../lib/fold";
import styles from "../styles/Register.module.css";

const SHOW = 50;

type Props = { wards: AdminUnit[]; value: string; disabled: boolean; error?: string; onChange: (code: string) => void };

export function WardPicker({ wards, value, disabled, error, onChange }: Props) {
  const id = useId();
  const chosen = wards.find((w) => w.code === value);
  const [query, setQuery] = useState<string | null>(null);
  const open = query !== null;
  const q = fold(query ?? "").trim();
  const matches = (q ? wards.filter((w) => fold(w.name).includes(q)) : wards).slice(0, SHOW);

  function pick(w: AdminUnit) {
    onChange(w.code);
    setQuery(null);
  }

  return (
    <div className={`field ${styles.combo}`}>
      <label htmlFor={id} className="field-label">
        <FieldLabel required>Phường/Xã</FieldLabel>
      </label>
      <input
        id={id}
        className="input"
        role="combobox"
        aria-expanded={open}
        aria-controls={`${id}-list`}
        aria-autocomplete="list"
        aria-invalid={error ? true : undefined}
        aria-describedby={error ? `${id}-loi` : undefined}
        disabled={disabled}
        placeholder={disabled ? "Chọn tỉnh trước" : "Gõ để tìm"}
        value={open ? (query ?? "") : (chosen?.name ?? "")}
        onFocus={() => setQuery("")}
        onChange={(e) => setQuery(e.target.value)}
        onBlur={() => setTimeout(() => setQuery(null), 150)}
        onKeyDown={(e) => {
          if (e.key === "Enter" && matches[0]) {
            e.preventDefault();
            pick(matches[0]);
          }
          if (e.key === "Escape") setQuery(null);
        }}
      />
      {open && !disabled ? (
        <div id={`${id}-list`} role="listbox" className={styles.comboList}>
          {matches.length === 0 ? <p className="p-3 text-muted">Không tìm thấy</p> : null}
          {matches.map((w) => (
            <button
              key={w.code}
              type="button"
              role="option"
              aria-selected={w.code === value}
              className={styles.comboItem}
              onMouseDown={(e) => e.preventDefault()}
              onClick={() => pick(w)}
            >
              {w.name}
            </button>
          ))}
        </div>
      ) : null}
      <FieldError id={`${id}-loi`}>{error}</FieldError>
    </div>
  );
}
