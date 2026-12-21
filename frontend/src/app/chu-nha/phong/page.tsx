// Phòng và người thuê: nhận người vào ở, sửa thông tin và xe, trả phòng (FR-ROOM-01, 02) – Tuấn.
import { RoomList } from "@/features/tenancy/components/RoomList";

// Đã kiểm tra đăng nhập ở trình duyệt (RoleGuard trong layout) nên được phép chặn khi điều hướng.
export const instant = false;

export default function ChuNhaPhongPage() {
  return (
    <main className="container-wide stack">
      <h1 className="page-title">Phòng và người thuê</h1>
      <RoomList />
    </main>
  );
}
