"use client";

// Hai thẻ sổ tay lớn: Sổ tay cho thuê (dẫn vào đăng ký nhà nếu chưa có nhà) và Sổ tay chi tiêu (F04, đang 404).
import Link from "next/link";
import { useEffect, useState } from "react";

import { Icon } from "@/components/ui/icons";
import { getMe } from "@/lib/auth";
import { getHousehold } from "@/features/setup/api";

import { givenName, rentalLink, type RentalState } from "./book-status";
import styles from "./Home.module.css";

export function BookPicker() {
  const [name, setName] = useState("");
  const [rental, setRental] = useState<RentalState>(null);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const [me, house] = await Promise.all([getMe(), getHousehold()]);
        if (cancelled) return;
        const membership = me.memberships.find((m) => m.household_id === house.id) ?? me.memberships[0];
        setName(givenName(me.display_name));
        setRental({ setupCompleted: house.setup_completed, isOwner: membership?.role === "owner" });
      } catch {
        // Không tải được thì vẫn hiện hai thẻ; bấm vào sổ cho thuê, trang đó tự báo lỗi.
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const link = rentalLink(rental);

  return (
    <>
      <div>
        <p className="eyebrow">Xin chào{name ? ` ${name}` : ""}</p>
        <h1 className="page-title">Hôm nay mở sổ nào?</h1>
      </div>
      <div className={styles.books}>
        <Link href={link.href} className={`${styles.book} ${styles.rental}`}>
          <svg className={styles.watermark} viewBox="0 0 120 100" aria-hidden="true">
            <path d="M10 50 60 8l50 42M22 42v52h76V42M50 94V66h20v28" />
          </svg>
          <span className={styles.tile}>
            <Icon name="house" />
          </span>
          <span className={styles.name}>Sổ tay cho thuê</span>
          <span className={styles.desc}>Phòng, người thuê, chỉ số điện nước, hóa đơn và tiền cọc.</span>
          <span className={styles.chips}>
            <span className={styles.chip}>Nhà lầu</span>
            <span className={styles.chip}>Dãy trọ</span>
          </span>
          <span className={styles.foot}>
            <span className={styles.status}>
              {link.status && (
                <>
                  <span className={link.pending ? styles.dotPending : styles.dotOk} aria-hidden="true" />
                  {link.status}
                </>
              )}
            </span>
            <span className={`${styles.cta} ${styles.ctaLight}`}>
              {link.action}
              <Icon name="chevron-right" />
            </span>
          </span>
        </Link>

        <Link href="/chu-nha/chi-tieu" className={`${styles.book} ${styles.spending}`}>
          <span className={`${styles.tile} ${styles.tileAccent}`}>
            <Icon name="wallet" />
          </span>
          <span className={styles.name}>Sổ tay chi tiêu</span>
          <span className={styles.desc}>Ghi thu chi hằng ngày của gia đình, xem tháng này tiêu bao nhiêu.</span>
          <span className={styles.chips}>
            <span className={styles.chip}>Ăn uống</span>
            <span className={styles.chip}>Điện nước</span>
            <span className={styles.chip}>Học hành</span>
          </span>
          <span className={styles.foot}>
            <span className={styles.status} />
            <span className={styles.cta}>
              Mở sổ
              <Icon name="chevron-right" />
            </span>
          </span>
        </Link>
      </div>
    </>
  );
}
