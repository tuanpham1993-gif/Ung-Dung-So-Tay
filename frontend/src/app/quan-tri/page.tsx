// Trang chính quản trị hệ thống. Tổng quan gói, hộ đăng ký làm ở F12 (cần F11).
import { AccountHome } from "@/components/AccountHome";

export const instant = false;

export default function QuanTriPage() {
  return <AccountHome note="Tài khoản quản trị hệ thống. Phần quản lý gói và hộ đăng ký sẽ có ở bản sau." />;
}
