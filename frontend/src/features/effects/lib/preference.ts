"use client";

// Nút bật/tắt hiệu ứng (F13). Lưu trên máy ở localStorage, mỗi máy một lựa chọn.
// Chưa chọn lần nào: bật, trừ khi máy đặt "giảm chuyển động" (prefers-reduced-motion) thì tắt.
import { useSyncExternalStore } from "react";

import { SEASONS, seasonOf, todayInVietnam, type Season } from "./season";

const KEY = "sotay.hieu-ung";
const EVENT = "sotay:hieu-ung";

function read(): boolean {
  try {
    const saved = window.localStorage.getItem(KEY);
    if (saved === "bat") return true;
    if (saved === "tat") return false;
  } catch {
    // Safari chế độ riêng tư có thể chặn localStorage: dùng mặc định.
  }
  return !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

function subscribe(onChange: () => void): () => void {
  const media = window.matchMedia("(prefers-reduced-motion: reduce)");
  window.addEventListener(EVENT, onChange);
  window.addEventListener("storage", onChange); // đổi ở tab khác
  media.addEventListener("change", onChange);
  return () => {
    window.removeEventListener(EVENT, onChange);
    window.removeEventListener("storage", onChange);
    media.removeEventListener("change", onChange);
  };
}

/** `null` khi đang dựng ở máy chủ (chưa biết lựa chọn): không vẽ gì để tránh lệch lúc hydrate. */
export function useEffectsEnabled(): boolean | null {
  return useSyncExternalStore(subscribe, read, () => null);
}

export function setEffectsEnabled(on: boolean): void {
  try {
    window.localStorage.setItem(KEY, on ? "bat" : "tat");
  } catch {
    // Không lưu được thì chỉ đổi trong phiên này.
  }
  window.dispatchEvent(new Event(EVENT));
}

function subscribeDay(onChange: () => void): () => void {
  // Mở app qua nửa đêm: tính lại khi quay lại tab và mỗi phút.
  const timer = window.setInterval(onChange, 60_000);
  document.addEventListener("visibilitychange", onChange);
  return () => {
    window.clearInterval(timer);
    document.removeEventListener("visibilitychange", onChange);
  };
}

function currentSeason(): Season {
  // Xem thử mùa khác: thêm ?hieu-ung=noel | tet-duong-lich | tet-nguyen-dan | binh-thuong vào đường dẫn.
  const forced = new URLSearchParams(window.location.search).get("hieu-ung");
  if (forced && (SEASONS as readonly string[]).includes(forced)) return forced as Season;
  return seasonOf(todayInVietnam());
}

export function useSeason(): Season | null {
  return useSyncExternalStore(subscribeDay, currentSeason, () => null);
}
