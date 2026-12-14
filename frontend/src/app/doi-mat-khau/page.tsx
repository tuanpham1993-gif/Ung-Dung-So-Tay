import type { Metadata } from "next";
import { AuthShell } from "@/components/auth/auth-shell";
import { ChangePasswordForm } from "@/components/auth/change-password-form";

export const metadata: Metadata = { title: "Tạo mật khẩu mới | Sổ tay Nhà mình" };

export default function DoiMatKhauPage() {
  return (
    <AuthShell
      eyebrow="Bước bảo mật"
      title="Tạo mật khẩu của bạn"
      description="Mật khẩu mới chỉ bạn biết và sẽ được dùng cho những lần đăng nhập sau."
    >
      <ChangePasswordForm />
    </AuthShell>
  );
}
