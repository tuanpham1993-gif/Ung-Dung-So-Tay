// Sửa khoản phí, đồng hồ, loại xe sau khi đã thiết lập nhà (FR-SET-03..06, 08) – Tuấn.
import { EditHub } from "@/features/setup/components/EditHub";

// Đã kiểm tra đăng nhập ở trình duyệt (RoleGuard trong layout) nên được phép chặn khi điều hướng.
export const instant = false;

export default function ChuNhaChinhSuaPage() {
  return (
    <main className="container-narrow stack">
      <EditHub />
    </main>
  );
}
