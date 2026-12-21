// Người thuê xem hóa đơn bằng đường dẫn riêng, không cần đăng nhập (F08, FR-ROOM-05, BR-30).
import { PublicInvoice } from "@/features/billing/components/PublicInvoice";

// Đường dẫn khác nhau cho mỗi hóa đơn, nội dung lấy từ máy chủ ở trình duyệt nên được phép chặn khi điều hướng.
export const instant = false;

export default async function HoaDonCongKhaiPage({ params }: { params: Promise<{ token: string }> }) {
  const { token } = await params;
  return <PublicInvoice token={token} />;
}
