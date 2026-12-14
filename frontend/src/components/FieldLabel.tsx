// Nhãn ô nhập: dấu * đỏ cho ô bắt buộc, "(không bắt buộc)" cho ô có thể bỏ qua; kèm dòng lỗi màu đỏ.
// CSS: src/styles/forms.css. Dùng chung cho FormField, PasswordField, DayField, MoneyField.
import type { ReactNode } from "react";

export function FieldLabel({ children, required, optional }: { children: ReactNode; required?: boolean; optional?: boolean }) {
  return (
    <>
      {children}
      {required ? (
        <span className="req" aria-hidden="true">
          {" "}
          *
        </span>
      ) : null}
      {optional ? <span className="opt"> (không bắt buộc)</span> : null}
    </>
  );
}

export function FieldError({ id, children }: { id?: string; children?: string }) {
  return children ? (
    <p id={id} role="alert" className="field-error">
      {children}
    </p>
  ) : null;
}
