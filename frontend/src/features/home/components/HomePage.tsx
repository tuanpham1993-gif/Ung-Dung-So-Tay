// Trang chủ cho khách. CSS riêng: ../styles/Home.module.css; CSS chung: src/styles/.
import Link from "next/link";

import styles from "../styles/Home.module.css";

const FEATURES = [
  { icon: "🏠", title: "Tiền phòng rõ ràng", text: "Hóa đơn điện, nước, phòng mỗi tháng gọn gàng, dễ đối chiếu." },
  { icon: "📲", title: "Thu tiền bằng mã QR", text: "Người thuê quét mã VietQR, tiền về là ghi nhận ngay." },
  { icon: "👨‍👩‍👧", title: "Cả nhà cùng xem", text: "Cấp tài khoản cho người nhà, mỗi người chỉ thấy phần của mình." },
];

export function HomePage() {
  return (
    <main className="page-bg flex flex-1 flex-col">
      <div className="container-narrow stack flex-1 justify-center gap-8 py-12">
        <header className={styles.hero}>
          <span aria-hidden className={styles.logo}>
            📒
          </span>
          <h1 className={styles.title}>Sổ tay tài chính gia đình</h1>
          <p className={styles.lead}>Quản lý tiền phòng trọ và chi tiêu của gia đình, đơn giản và minh bạch.</p>
        </header>

        <Link href="/dang-nhap" className="btn btn-primary btn-lg">
          Đăng nhập
        </Link>

        <ul className={styles.features}>
          {FEATURES.map((f) => (
            <li key={f.title} className={styles.feature}>
              <span aria-hidden className={styles.featureIcon}>
                {f.icon}
              </span>
              <div>
                <p className={styles.featureTitle}>{f.title}</p>
                <p className="text-muted">{f.text}</p>
              </div>
            </li>
          ))}
        </ul>
      </div>
    </main>
  );
}
