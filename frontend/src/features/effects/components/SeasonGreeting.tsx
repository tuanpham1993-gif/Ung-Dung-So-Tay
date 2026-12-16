"use client";

// Lời chúc theo mùa, hiện cùng hiệu ứng (tắt hiệu ứng thì ẩn). Ngày thường không hiện gì.
import { useEffectsEnabled, useSeason } from "../lib/preference";
import { todayInVietnam, zodiacYear } from "../lib/season";
import styles from "../styles/Effects.module.css";

// Tạm dùng emoji cho con giáp; bước làm bộ nhận diện trên Canva sẽ thay bằng hình vẽ.
const ANIMAL_EMOJI = ["🐭", "🐃", "🐯", "🐱", "🐲", "🐍", "🐴", "🐐", "🐵", "🐓", "🐶", "🐷"];

export function SeasonGreeting() {
  const enabled = useEffectsEnabled();
  const season = useSeason();
  if (!enabled || !season || season === "binh-thuong") return null;

  if (season === "noel") {
    return <p className={`${styles.greeting} ${styles.greetingNoel}`}>Giáng sinh an lành</p>;
  }
  const today = todayInVietnam();
  if (season === "tet-duong-lich") {
    const year = today.month === 12 ? today.year + 1 : today.year;
    return <p className={styles.greeting}>Chúc mừng năm mới {year}</p>;
  }
  // Tết Nguyên Đán luôn rơi vào tháng 1–2; xem thử (?hieu-ung=) vào tháng khác thì lấy Tết sắp tới.
  const year = today.month <= 2 ? today.year : today.year + 1;
  const z = zodiacYear(year);
  return (
    <p className={styles.greeting}>
      <span aria-hidden="true" className={styles.animal}>
        {ANIMAL_EMOJI[z.index]}
      </span>
      Xuân {z.name}, năm con {z.animal}
    </p>
  );
}
