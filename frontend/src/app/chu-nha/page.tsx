// Trang chủ chủ nhà: danh sách phòng theo lầu, tổng đã thu/phải thu (FR-ROOM-01).
import Link from "next/link";

// Đã kiểm tra đăng nhập ở trình duyệt (RoleGuard trong layout) nên được phép chặn khi điều hướng.
export const instant = false;

export default function ChuNhaPage() {
  return (
    <main className="container-narrow stack">
      <h1 className="page-title">Trang chủ chủ nhà</h1>
      <p className="text-muted">Danh sách phòng theo lầu, tổng đã thu/phải thu: đang xây dựng.</p>
      <Link href="/chu-nha/phong" className="btn btn-primary">
        Phòng và người thuê
      </Link>
      <Link href="/chu-nha/thiet-lap" className="btn">
        Thiết lập nhà
      </Link>
      <Link href="/chu-nha/thiet-lap/chinh-sua" className="btn">
        Sửa phí, đồng hồ, loại xe
      </Link>
    </main>
  );
}
