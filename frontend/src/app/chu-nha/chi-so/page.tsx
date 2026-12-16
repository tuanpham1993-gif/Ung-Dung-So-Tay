// Nhập chỉ số đồng hồ cuối kỳ (FR-ROOM-03, BR-01) – Tuấn, F07.
import { ReadingsScreen } from "@/features/billing/components/ReadingsScreen";

// Đã kiểm tra đăng nhập ở trình duyệt (RoleGuard trong layout) nên được phép chặn khi điều hướng.
export const instant = false;

export default function ChuNhaChiSoPage() {
  return (
    <main className="container-narrow stack">
      <h1 className="page-title">Nhập chỉ số điện nước</h1>
      <ReadingsScreen />
    </main>
  );
}
