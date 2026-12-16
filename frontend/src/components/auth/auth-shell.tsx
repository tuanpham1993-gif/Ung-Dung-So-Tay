import type { ReactNode } from "react";

import { EffectsToggle } from "@/features/effects/components/EffectsToggle";

import { BackButton } from "../BackButton";
import { BrandMark } from "../brand-mark";
import { Icon } from "../ui/icons";

// Khung trang đăng nhập/đổi mật khẩu: thẻ chia đôi, bên trái lời chào nền xanh cắt chéo, bên phải biểu mẫu.
// Điện thoại: lời chào thành dải trên cùng, cạnh dưới chéo. CSS: src/styles/auth.css.
export function AuthShell({
  children,
  eyebrow,
  title,
  description,
  backHref,
  formTitle,
}: {
  children: ReactNode;
  eyebrow: string;
  title: string;
  description: string;
  backHref?: string;
  formTitle?: string;
}) {
  return (
    <main className="auth-page">
      <div className="auth-wrap">
        <div className="auth-top">
          {backHref ? (
            <div className="-ml-2">
              <BackButton href={backHref} />
            </div>
          ) : (
            <span />
          )}
          <EffectsToggle />
        </div>

        <div className="auth-card">
          <section className="auth-welcome">
            <div className="auth-brand">
              <BrandMark compact light />
            </div>
            <div className="auth-welcome-text">
              <p className="auth-eyebrow">{eyebrow}</p>
              <h1 className="auth-title">{title}</h1>
              <p className="auth-desc">{description}</p>
            </div>
            <span className="auth-badge">
              <Icon name="shield" className="h-4 w-4" />
              Bảo mật
            </span>
          </section>

          <section className="auth-form">
            {formTitle ? <h2 className="auth-form-title">{formTitle}</h2> : null}
            {children}
          </section>
        </div>

        <footer className="auth-footer">Dữ liệu được bảo vệ và chỉ hiển thị đúng vai trò của bạn.</footer>
      </div>
    </main>
  );
}
