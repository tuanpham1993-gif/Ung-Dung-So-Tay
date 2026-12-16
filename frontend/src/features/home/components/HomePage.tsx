// Trang đầu cho khách. CSS riêng: ../styles/Home.module.css; CSS chung: src/styles/.
import Link from "next/link";

import { LogoHouse } from "@/components/brand-mark";
import { Icon, type IconName } from "@/components/ui/icons";
import { EffectsToggle } from "@/features/effects/components/EffectsToggle";
import { SeasonGreeting } from "@/features/effects/components/SeasonGreeting";

import styles from "../styles/Home.module.css";

const FEATURES: { icon: IconName; title: string; text: string }[] = [
  { icon: "receipt", title: "Tiền phòng rõ ràng", text: "Hóa đơn điện, nước, phòng mỗi tháng gọn gàng, dễ đối chiếu." },
  { icon: "qr", title: "Thu tiền bằng mã QR", text: "Người thuê quét mã VietQR, tiền về là ghi nhận ngay." },
  { icon: "users", title: "Cả nhà cùng xem", text: "Cấp tài khoản cho người nhà, mỗi người chỉ thấy phần của mình." },
];

export function HomePage() {
  return (
    <main className="page-bg flex flex-1 flex-col">
      <div className="container-narrow stack flex-1 gap-8 pt-4">
        <div className="flex justify-end">
          <EffectsToggle />
        </div>
        <header className={styles.hero}>
          <LogoHouse className={styles.logo} />
          <SeasonGreeting />
          <h1 className={styles.title}>
            Sổ tay <span className={styles.titleBrand}>Nhà mình</span>
          </h1>
          <p className={styles.lead}>Quản lý tiền phòng trọ và chi tiêu gia đình, đơn giản và minh bạch.</p>
        </header>

        <div className="stack gap-3">
          <Link href="/dang-nhap" className="btn btn-primary btn-lg btn-block">
            Đăng nhập
          </Link>
          <Link href="/dang-ky" className="btn btn-lg btn-block">
            Chủ nhà mới? Tạo tài khoản
          </Link>
        </div>

        <ul className={styles.features}>
          {FEATURES.map((f) => (
            <li key={f.title} className={styles.feature}>
              <span aria-hidden className="icon-tile">
                <Icon name={f.icon} />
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
