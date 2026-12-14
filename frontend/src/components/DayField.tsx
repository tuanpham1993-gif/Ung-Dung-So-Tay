"use client";

// Ô chọn ngày trong tháng (1–31): gõ số trực tiếp hoặc mở lịch để chọn.
// Dùng cho ngày chốt số, hạn đóng, ngày nhắc (FR-SET-07). Giá trị là chuỗi số, để trống = chưa cài.
// CSS: src/styles/forms.css.
import { useId, useState } from "react";

const DAYS = Array.from({ length: 31 }, (_, i) => i + 1);

type Props = { label: string; value: string; onChange: (value: string) => void; hint?: string };

export function DayField({ label, value, onChange, hint }: Props) {
  const id = useId();
  const [open, setOpen] = useState(false);
  const selected = value === "" ? null : Number(value);

  function onType(raw: string) {
    const digits = raw.replace(/\D/g, "").slice(0, 2);
    onChange(digits === "" ? "" : String(Math.min(31, Number(digits))));
  }

  return (
    <div className={`field${open ? " day-field-open" : ""}`}>
      <label htmlFor={id} className="field-label">
        {label}
      </label>
      <div className="input-group">
        <input
          id={id}
          className="input"
          inputMode="numeric"
          placeholder="1 – 31"
          value={value}
          onChange={(e) => onType(e.target.value)}
          onBlur={() => value === "0" && onChange("")}
        />
        <button
          type="button"
          className="input-toggle"
          aria-expanded={open}
          aria-controls={`${id}-lich`}
          onClick={() => setOpen((o) => !o)}
        >
          {open ? "Đóng" : "Lịch"}
        </button>
      </div>
      {open ? (
        <div id={`${id}-lich`} className="day-picker" role="group" aria-label={`Chọn ${label.toLowerCase()}`}>
          <div className="day-grid">
            {DAYS.map((d) => (
              <button
                key={d}
                type="button"
                className="day-cell"
                aria-pressed={selected === d}
                onClick={() => {
                  onChange(String(d));
                  setOpen(false);
                }}
              >
                {d}
              </button>
            ))}
          </div>
          <button
            type="button"
            className="day-clear"
            onClick={() => {
              onChange("");
              setOpen(false);
            }}
          >
            Để trống, cài sau
          </button>
        </div>
      ) : null}
      {hint ? <p className="field-hint">{hint}</p> : null}
    </div>
  );
}
