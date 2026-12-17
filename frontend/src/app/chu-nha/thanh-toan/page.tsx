// Thu tiền tháng: ai đã đóng, ai còn nợ, nút Đã thu (F08 FR-ROOM-06, F07 FR-ROOM-01) – Tuấn.
// VietQR và ngân hàng tự khớp (FR-ROOM-05, 07) làm sau.
import { Suspense } from "react";

import { CollectScreen } from "@/features/billing/components/CollectScreen";

// Đã kiểm tra đăng nhập ở trình duyệt (RoleGuard trong layout) nên được phép chặn khi điều hướng.
export const instant = false;

export default function ThanhToanPage() {
  return (
    <main className="container-narrow stack">
      <h1 className="page-title">Thu tiền tháng</h1>
      <Suspense>
        <CollectScreen />
      </Suspense>
    </main>
  );
}
