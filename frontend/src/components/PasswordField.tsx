"use client";

// Ô mật khẩu có nút Hiện/Ẩn và cảnh báo Caps Lock (nguyên nhân sai mật khẩu hay gặp nhất).
// CSS: src/styles/forms.css. Chuyển từ EduMentor, chỉ giữ phần dùng được.
import { useState, type InputHTMLAttributes } from "react";

import { FieldError, FieldLabel } from "@/components/FieldLabel";
import { Icon, type IconName } from "@/components/ui/icons";

type Props = { label: string; hint?: string; error?: string; optional?: boolean; icon?: IconName } & Omit<InputHTMLAttributes<HTMLInputElement>, "type">;

export function PasswordField({ label, hint, error, optional, required, id, icon, onKeyDown, onKeyUp, ...rest }: Props) {
  const [visible, setVisible] = useState(false);
  const [capsLock, setCapsLock] = useState(false);
  const inputId = id ?? rest.name;
  const errorId = `${inputId}-loi`;

  function checkCapsLock(e: React.KeyboardEvent<HTMLInputElement>) {
    setCapsLock(e.getModifierState("CapsLock"));
  }

  return (
    <div className="field">
      <label htmlFor={inputId} className="field-label">
        <FieldLabel required={required} optional={optional}>
          {label}
        </FieldLabel>
      </label>
      <div className={icon ? "input-group has-icon" : "input-group"}>
        {icon ? <Icon name={icon} className="input-icon" /> : null}
        <input
          id={inputId}
          className="input"
          type={visible ? "text" : "password"}
          aria-required={required || undefined}
          aria-invalid={error ? true : undefined}
          aria-describedby={error ? errorId : undefined}
          onKeyDown={(e) => {
            checkCapsLock(e);
            onKeyDown?.(e);
          }}
          onKeyUp={(e) => {
            checkCapsLock(e);
            onKeyUp?.(e);
          }}
          {...rest}
        />
        <button
          type="button"
          className="input-toggle"
          aria-pressed={visible}
          aria-label={visible ? "Ẩn mật khẩu" : "Hiện mật khẩu"}
          onClick={() => setVisible((v) => !v)}
        >
          {visible ? "Ẩn" : "Hiện"}
        </button>
      </div>
      <FieldError id={errorId}>{error}</FieldError>
      {capsLock ? <p className="field-warn">Caps Lock đang bật</p> : null}
      {hint ? <p className="field-hint">{hint}</p> : null}
    </div>
  );
}
