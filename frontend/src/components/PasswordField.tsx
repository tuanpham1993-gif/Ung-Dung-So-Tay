"use client";

// Ô mật khẩu có nút Hiện/Ẩn và cảnh báo Caps Lock (nguyên nhân sai mật khẩu hay gặp nhất).
// CSS: src/styles/forms.css. Chuyển từ EduMentor, chỉ giữ phần dùng được.
import { useState, type InputHTMLAttributes } from "react";

type Props = { label: string; hint?: string } & Omit<InputHTMLAttributes<HTMLInputElement>, "type">;

export function PasswordField({ label, hint, id, onKeyDown, onKeyUp, ...rest }: Props) {
  const [visible, setVisible] = useState(false);
  const [capsLock, setCapsLock] = useState(false);
  const inputId = id ?? rest.name;

  function checkCapsLock(e: React.KeyboardEvent<HTMLInputElement>) {
    setCapsLock(e.getModifierState("CapsLock"));
  }

  return (
    <div className="field">
      <label htmlFor={inputId} className="field-label">
        {label}
      </label>
      <div className="input-group">
        <input
          id={inputId}
          className="input"
          type={visible ? "text" : "password"}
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
      {capsLock ? <p className="field-warn">Caps Lock đang bật</p> : null}
      {hint ? <p className="field-hint">{hint}</p> : null}
    </div>
  );
}
