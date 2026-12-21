import { AppHeader } from "@/components/AppHeader";
import { RoleGuard } from "@/components/RoleGuard";
import { SideMenu } from "@/features/shell/SideMenu";

// Layout chờ kiểm tra đăng nhập ở trình duyệt nên được phép chặn khi điều hướng.
export const instant = false;

// Máy tính: menu trái + nội dung. Điện thoại: thanh đầu trang (menu trái ẩn).
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <RoleGuard area="chu-nha">
      <div className="flex min-h-dvh">
        <SideMenu />
        <div className="min-w-0 flex-1">
          <div className="lg:hidden">
            <AppHeader homeHref="/chu-nha" />
          </div>
          {children}
        </div>
      </div>
    </RoleGuard>
  );
}
