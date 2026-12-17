// Sổ tay cho thuê: lối vào các phần đã làm xong (F02, F03, F07, F08).
import Link from "next/link";

import { Icon, type IconName } from "@/components/ui/icons";
import { SeasonGreeting } from "@/features/effects/components/SeasonGreeting";

// Đã kiểm tra đăng nhập ở trình duyệt (RoleGuard trong layout) nên được phép chặn khi điều hướng.
export const instant = false;

const ENTRIES: { href: string; title: string; text: string; icon: IconName; main?: boolean }[] = [
  {
    href: "/chu-nha/thanh-toan",
    title: "Thu tiền tháng",
    text: "Ai đã đóng, ai còn nợ, bấm Đã thu",
    icon: "wallet",
    main: true,
  },
  {
    href: "/chu-nha/phong",
    title: "Phòng và người thuê",
    text: "Nhận người vào ở, sửa thông tin, xe",
    icon: "users",
  },
  {
    href: "/chu-nha/chi-so",
    title: "Nhập chỉ số điện nước",
    text: "Ghi số đồng hồ từng phòng, hóa đơn điện lực",
    icon: "zap",
  },
  {
    href: "/chu-nha/hoa-don",
    title: "Hóa đơn tháng",
    text: "Lập, xem trước và gửi hóa đơn cho từng phòng",
    icon: "receipt",
  },
  {
    href: "/chu-nha/thiet-lap",
    title: "Thiết lập nhà",
    text: "Loại nhà, số phòng, ngày chốt, khoản phí",
    icon: "house",
  },
  {
    href: "/chu-nha/thiet-lap/chinh-sua",
    title: "Sửa phí, đồng hồ, loại xe",
    text: "Thêm, sửa khoản phí và đơn giá",
    icon: "settings",
  },
];

export default function ChoThuePage() {
  return (
    <main className="container-narrow stack">
      <SeasonGreeting />
      <div>
        <p className="eyebrow">Sổ tay cho thuê</p>
        <h1 className="page-title">Hôm nay làm gì?</h1>
      </div>
      <ul className="stack">
        {ENTRIES.map((e) => (
          <li key={e.href}>
            <Link href={e.href} className="card flex min-h-20 items-center gap-4 transition hover:border-brand">
              <span className={e.main ? "icon-tile icon-tile-accent" : "icon-tile"}>
                <Icon name={e.icon} />
              </span>
              <span className="flex min-w-0 flex-1 flex-col">
                <span className="text-lg font-bold">{e.title}</span>
                <span className="text-muted">{e.text}</span>
              </span>
              <Icon name="chevron-right" className="h-5 w-5 shrink-0 text-muted" />
            </Link>
          </li>
        ))}
      </ul>
    </main>
  );
}
