import type { Metadata } from "next";
import { AuthShell } from "@/components/auth/auth-shell";
import { LoginForm } from "@/components/auth/login-form";

export const metadata: Metadata = { title: "Đăng nhập | Sổ tay Nhà mình" };

export default function DangNhapPage() {
  return (
    <AuthShell
      eyebrow="Chào mừng trở lại"
      title="Quản lý nhà mình nhẹ tênh"
      description="Đăng nhập để xem tiền phòng, hóa đơn và chi tiêu gia đình trong một nơi."
    >
      <LoginForm />
    </AuthShell>
  );
}
