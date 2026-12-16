"use client";

// Bước 1: chọn kiểu nhà. Chỉ quyết định app hỏi những cấp nào ở bước 2 (dãy, lầu); không lưu vào dữ liệu.
import type { HouseTypePreset } from "../api";
import styles from "../styles/Setup.module.css";

type Props = { types: HouseTypePreset[]; selected: string | null; onSelect: (key: string) => void; onNext: () => void };

export function StepHouseType({ types, selected, onSelect, onNext }: Props) {
  return (
    <section className="stack">
      <h2 className="page-title">Nhà của bạn thuộc kiểu nào?</h2>
      {types.map((t) => (
        <button
          key={t.key}
          type="button"
          aria-pressed={selected === t.key}
          className={`${styles.choice} ${selected === t.key ? styles.choiceOn : ""}`}
          onClick={() => onSelect(t.key)}
        >
          <span className={styles.choiceTitle}>{t.label}</span>
          <span className="text-muted">{t.description}</span>
        </button>
      ))}
      <div className={styles.nav}>
        <button type="button" className="btn btn-primary" disabled={!selected} onClick={onNext}>
          Tiếp tục
        </button>
      </div>
    </section>
  );
}
