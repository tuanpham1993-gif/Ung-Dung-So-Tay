// Lập, xem trước, gửi hóa đơn tháng (FR-ROOM-04, BR-03, BR-14, BR-21) – Tuấn, F07.
import { InvoicesScreen } from "@/features/billing/components/InvoicesScreen";

// Đã kiểm tra đăng nhập ở trình duyệt (RoleGuard trong layout) nên được phép chặn khi điều hướng.
export const instant = false;

export default function ChuNhaHoaDonPage() {
  return (
    <main className="container-wide stack">
      <h1 className="page-title">Hóa đơn và thu tiền</h1>
      <InvoicesScreen />
    </main>
  );
}
