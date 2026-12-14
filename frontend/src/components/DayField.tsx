"use client";

// Ô chọn ngày trong tháng (1–31): gõ số trực tiếp hoặc mở bánh xe cuộn để chọn.
// Dùng cho ngày chốt số, hạn đóng, ngày nhắc (FR-SET-07). Giá trị là chuỗi số, để trống = chưa cài.
// CSS: src/styles/forms.css (khối "Lịch cuộn"); ITEM_PX phải khớp --wheel-item trong CSS.
import { useEffect, useId, useRef, useState } from "react";

import { FieldError, FieldLabel } from "@/components/FieldLabel";

const DAYS = Array.from({ length: 31 }, (_, i) => i + 1);
const ITEM_PX = 44;

type Props = {
  label: string;
  value: string;
  onChange: (value: string) => void;
  hint?: string;
  required?: boolean;
  optional?: boolean;
  error?: string;
};

export function DayField({ label, value, onChange, hint, required, optional, error }: Props) {
  const id = useId();
  const [open, setOpen] = useState(false);
  const [draft, setDraft] = useState(1);
  const wheel = useRef<HTMLDivElement>(null);

  function openWheel() {
    setDraft(value === "" ? 1 : Number(value));
    setOpen(true);
  }

  // Khi mở: cuộn tới ngày đang chọn (không có hiệu ứng).
  useEffect(() => {
    if (open && wheel.current) wheel.current.scrollTop = (draft - 1) * ITEM_PX;
    // chỉ chạy lúc mở; draft thay đổi do cuộn không được kéo cuộn ngược
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open]);

  function onType(raw: string) {
    const digits = raw.replace(/\D/g, "").slice(0, 2);
    onChange(digits === "" ? "" : String(Math.min(31, Number(digits))));
  }

  function step(delta: number) {
    wheel.current?.scrollBy({ top: delta * ITEM_PX, behavior: "smooth" });
  }

  function onScroll(e: React.UIEvent<HTMLDivElement>) {
    const index = Math.round(e.currentTarget.scrollTop / ITEM_PX);
    setDraft(Math.min(31, Math.max(1, index + 1)));
  }

  function onKeyDown(e: React.KeyboardEvent) {
    if (e.key === "ArrowUp" || e.key === "ArrowDown") {
      e.preventDefault();
      step(e.key === "ArrowUp" ? -1 : 1);
    }
  }

  return (
    <div className={`field${open ? " day-field-open" : ""}`}>
      <label htmlFor={id} className="field-label">
        <FieldLabel required={required} optional={optional}>
          {label}
        </FieldLabel>
      </label>
      <div className="input-group">
        <input
          id={id}
          className="input"
          inputMode="numeric"
          placeholder="1 – 31"
          aria-required={required || undefined}
          aria-invalid={error ? true : undefined}
          value={value}
          onChange={(e) => onType(e.target.value)}
          onBlur={() => value === "0" && onChange("")}
        />
        <button
          type="button"
          className="input-toggle"
          aria-expanded={open}
          aria-controls={`${id}-lich`}
          onClick={() => (open ? setOpen(false) : openWheel())}
        >
          {open ? "Đóng" : "Lịch"}
        </button>
      </div>
      {open ? (
        <div id={`${id}-lich`} className="wheel" role="group" aria-label={`Chọn ${label.toLowerCase()}`}>
          <p className="wheel-title">Ngày</p>
          <button type="button" className="wheel-arrow" aria-label="Ngày trước" onClick={() => step(-1)}>
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="m6 15 6-6 6 6" />
            </svg>
          </button>
          <div className="wheel-window">
            <div
              ref={wheel}
              className="wheel-list"
              role="listbox"
              tabIndex={0}
              aria-label="Ngày trong tháng"
              aria-activedescendant={`${id}-d${draft}`}
              onScroll={onScroll}
              onKeyDown={onKeyDown}
            >
              {DAYS.map((d) => (
                <div
                  key={d}
                  id={`${id}-d${d}`}
                  role="option"
                  aria-selected={d === draft}
                  className="wheel-item"
                  onClick={() =>
                    wheel.current?.scrollTo({ top: (d - 1) * ITEM_PX, behavior: "smooth" })
                  }
                >
                  {d}
                </div>
              ))}
            </div>
          </div>
          <button type="button" className="wheel-arrow" aria-label="Ngày sau" onClick={() => step(1)}>
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="m6 9 6 6 6-6" />
            </svg>
          </button>
          <p className="wheel-result">Đã chọn: ngày {draft}</p>
          <div className="wheel-actions">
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
            <button
              type="button"
              className="btn btn-primary"
              onClick={() => {
                onChange(String(draft));
                setOpen(false);
              }}
            >
              Chọn ngày {draft}
            </button>
          </div>
        </div>
      ) : null}
      <FieldError>{error}</FieldError>
      {hint ? <p className="field-hint">{hint}</p> : null}
    </div>
  );
}
