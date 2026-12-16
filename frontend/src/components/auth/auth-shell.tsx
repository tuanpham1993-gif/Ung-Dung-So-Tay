import type { ReactNode } from "react";
import { BackButton } from "../BackButton";
import { BrandMark } from "../brand-mark";
import { Icon } from "../ui/icons";

// Khung trang đăng nhập/đổi mật khẩu: lời chào nền xanh có cạnh dưới chéo ở trên, biểu mẫu ở dưới.
// Mọi cỡ màn hình dùng chung một bố cục. CSS: src/styles/auth.css.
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
        {backHref ? (
          <div className="-ml-2 mb-3">
            <BackButton href={backHref} />
          </div>
        ) : null}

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
