// Trang chủ sau đăng nhập: hai sổ tay (F13). Sổ tay chi tiêu trả 404 tới khi làm F04.
import { BookPicker } from "@/features/home/BookPicker";
import { SeasonGreeting } from "@/features/effects/components/SeasonGreeting";
import styles from "@/features/home/Home.module.css";

// Đã kiểm tra đăng nhập ở trình duyệt (RoleGuard trong layout) nên được phép chặn khi điều hướng.
export const instant = false;

export default function ChuNhaPage() {
  return (
    <main className={`container-narrow stack ${styles.page}`}>
      <SeasonGreeting />
      <BookPicker />
    </main>
  );
}
