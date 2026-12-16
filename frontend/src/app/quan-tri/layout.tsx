import { AppHeader } from "@/components/AppHeader";
import { RoleGuard } from "@/components/RoleGuard";

// Layout chờ kiểm tra đăng nhập ở trình duyệt nên được phép chặn khi điều hướng.
export const instant = false;

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <RoleGuard area="quan-tri">
      <AppHeader homeHref="/quan-tri" />
      {children}
    </RoleGuard>
  );
}
