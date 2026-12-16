"use client";

// Lớp hiệu ứng theo ngày, đặt một lần ở app/layout.tsx (F13).
// Không chặn bấm, không đọc bởi trình đọc màn hình, tắt được bằng EffectsToggle.
import { useEffect, useRef } from "react";

import { startEffect } from "../lib/engine";
import { useEffectsEnabled, useSeason } from "../lib/preference";
import styles from "../styles/Effects.module.css";

function cssVar(name: string): string {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

export function SeasonalEffects() {
  const enabled = useEffectsEnabled();
  const season = useSeason();
  const ref = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    if (!enabled || !season || !ref.current) return;
    return startEffect(ref.current, season, {
      brand: cssVar("--brand"),
      accent: cssVar("--accent"),
      gold: cssVar("--festive-gold"),
      red: cssVar("--festive-red"),
    });
  }, [enabled, season]);

  if (!enabled || !season) return null;
  return <canvas ref={ref} aria-hidden="true" className={styles.canvas} />;
}
