// Trang chính người thuê. Hóa đơn, thanh toán, sổ chi tiêu riêng làm ở F09 (cần F07, F08).
import { AccountHome } from "@/components/AccountHome";

export const instant = false;

export default function NguoiThuePage() {
  return <AccountHome note="Hóa đơn và thanh toán của phòng sẽ hiện ở đây khi chủ nhà bắt đầu lập hóa đơn trên app." />;
}
