"use client";

// Chọn kỳ: lùi/tiến một tháng. Hiện khoảng ngày thật của kỳ theo ngày chốt của hộ.
import type { Period } from "../api";
import { vnDate } from "../api";
import styles from "../styles/Billing.module.css";

type Props = {
  year: number;
  month: number;
  period: Period | null;
  onShift: (delta: number) => void;
};

export function PeriodBar({ year, month, period, onShift }: Props) {
  return (
    <div className={styles.periodBar}>
      <button type="button" className={`btn ${styles.secondary}`} aria-label="Kỳ trước" onClick={() => onShift(-1)}>
        ‹
      </button>
      <p className={styles.periodTitle}>
        Kỳ tháng {month}/{year}
        <br />
        <span className={styles.periodRange}>
          {period ? `${vnDate(period.start_date)} → ${vnDate(period.end_date)}` : " "}
        </span>
      </p>
      <button type="button" className={`btn ${styles.secondary}`} aria-label="Kỳ sau" onClick={() => onShift(1)}>
        ›
      </button>
    </div>
  );
}
