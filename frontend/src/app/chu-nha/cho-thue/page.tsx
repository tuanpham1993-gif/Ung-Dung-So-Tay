// Trang chủ Sổ tay cho thuê: số liệu của kỳ, việc của kỳ, điều cần để ý, phòng chưa đóng tiền (F07, F08).
import { SeasonGreeting } from "@/features/effects/components/SeasonGreeting";
import { RentalHome } from "@/features/home/components/RentalHome";

// Đã kiểm tra đăng nhập ở trình duyệt (RoleGuard trong layout) nên được phép chặn khi điều hướng.
export const instant = false;

export default function ChoThuePage() {
  return (
    <main className="container-wide stack">
      <SeasonGreeting />
      <RentalHome />
    </main>
  );
}
