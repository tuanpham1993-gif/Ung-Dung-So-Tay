// Trình thiết lập nhà 5 bước (FR-SET-01) – Tuấn. Giao diện ở src/features/setup.
import { SetupWizard } from "@/features/setup/components/SetupWizard";

// Đã kiểm tra đăng nhập ở trình duyệt (RoleGuard trong layout) nên được phép chặn khi điều hướng.
export const instant = false;

export default function ChuNhaThietLapPage() {
  return (
    <main className="container-narrow stack">
      <SetupWizard />
    </main>
  );
}
