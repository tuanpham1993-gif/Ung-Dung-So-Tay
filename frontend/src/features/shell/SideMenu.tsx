"use client";

// Menu trái cố định của khu chủ nhà (thiết kế khung chung, SRS mục 8). Chỉ liệt kê trang đã có thật:
// Sổ thu chi, Báo cáo, Giá đền đồ đạc thêm vào khi các trang đó làm xong.
// Điện thoại (< 64rem): ẩn, dùng thanh đầu trang như cũ.
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { LogoHouse } from "@/components/brand-mark";
import { Icon, type IconName } from "@/components/ui/icons";
import { EffectsToggle } from "@/features/effects/components/EffectsToggle";
import { getMe, logout, type Me } from "@/lib/auth";

import styles from "./SideMenu.module.css";

type Item = { href: string; label: string; icon: IconName; exact?: boolean; activeFor?: string };
const GROUPS: { title?: string; items: Item[] }[] = [
  {
    items: [
      { href: "/chu-nha", label: "Trang chủ", icon: "house", exact: true },
      { href: "/chu-nha/phong", label: "Phòng và người thuê", icon: "building" },
      { href: "/chu-nha/chi-so", label: "Nhập chỉ số", icon: "zap" },
      { href: "/chu-nha/hoa-don", label: "Hóa đơn", icon: "receipt" },
      { href: "/chu-nha/thanh-toan", label: "Thu tiền", icon: "wallet" },
    ],
  },
  { title: "Quản lý", items: [{ href: "/chu-nha/thiet-lap/chinh-sua", label: "Cài đặt nhà", icon: "settings", activeFor: "/chu-nha/thiet-lap" }] },
];

export function SideMenu() {
  const path = usePathname();
  const router = useRouter();
  const [leaving, setLeaving] = useState(false);
  async function onLogout() {
    setLeaving(true);
    try {
      await logout();
    } catch {
      // Mất mạng: token trên máy đã xóa trong logout(), vẫn cho ra trang đăng nhập.
    }
    router.replace("/dang-nhap");
  }
  const [me, setMe] = useState<Me | null>(null);
  useEffect(() => {
    getMe()
      .then(setMe)
      .catch(() => setMe(null));
  }, []);
  const role = me?.memberships[0]?.role === "family" ? "Người nhà" : "Chủ nhà";

  return (
    <nav className={styles.menu} aria-label="Menu chính">
      <Link href="/chu-nha" className={styles.brand}>
        <LogoHouse className={styles.logo} />
        <span className={styles.brandText}>
          <span className={styles.small}>Sổ tay</span>
          <span className={styles.name}>Nhà mình</span>
        </span>
      </Link>
      {GROUPS.map((group, i) => (
        <div key={i} className={styles.group}>
          {group.title && <p className={styles.groupTitle}>{group.title}</p>}
          {group.items.map((item) => {
            const base = item.activeFor ?? item.href;
            const active = item.exact ? path === item.href : path === base || path.startsWith(base + "/");
            return (
              <Link
                key={item.href}
                href={item.href}
                aria-current={active ? "page" : undefined}
                className={`${styles.item} ${active ? styles.active : ""}`}
              >
                <Icon name={item.icon} width={20} height={20} />
                {item.label}
              </Link>
            );
          })}
        </div>
      ))}
      <div className={styles.user}>
        {me && (
          <>
            <span className={styles.avatar} aria-hidden="true">
              {me.display_name.trim().slice(0, 1).toUpperCase()}
            </span>
            <span className={styles.brandText}>
              <span className={styles.userName}>{me.display_name}</span>
              <span className={styles.small}>{role}</span>
            </span>
          </>
        )}
        <EffectsToggle />
        <button type="button" className="icon-btn" aria-label="Đăng xuất" title="Đăng xuất" disabled={leaving} onClick={onLogout}>
          <Icon name="log-out" />
        </button>
      </div>
    </nav>
  );
}
