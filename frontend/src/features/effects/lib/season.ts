// Chọn hiệu ứng theo ngày (F13). Thuần hàm, không phụ thuộc React, có test ở season.test.ts.
// Ngày luôn tính theo giờ Việt Nam (Asia/Ho_Chi_Minh, UTC+7), không theo giờ máy.
// Âm lịch: thuật toán của Hồ Ngọc Đức (https://www.informatik.uni-leipzig.de/~duc/amlich/), múi giờ 7.

export type Season = "binh-thuong" | "noel" | "tet-duong-lich" | "tet-nguyen-dan";

export type SolarDate = { day: number; month: number; year: number };

const TZ = 7;

function int(x: number): number {
  return Math.floor(x);
}

/** Số ngày Julius của một ngày dương lịch. */
export function jdFromDate(dd: number, mm: number, yy: number): number {
  const a = int((14 - mm) / 12);
  const y = yy + 4800 - a;
  const m = mm + 12 * a - 3;
  let jd = dd + int((153 * m + 2) / 5) + 365 * y + int(y / 4) - int(y / 100) + int(y / 400) - 32045;
  if (jd < 2299161) jd = dd + int((153 * m + 2) / 5) + 365 * y + int(y / 4) - 32083;
  return jd;
}

export function jdToDate(jd: number): SolarDate {
  let a: number;
  let b: number;
  let c: number;
  if (jd > 2299160) {
    a = jd + 32044;
    b = int((4 * a + 3) / 146097);
    c = a - int((b * 146097) / 4);
  } else {
    b = 0;
    c = jd + 32082;
  }
  const d = int((4 * c + 3) / 1461);
  const e = c - int((1461 * d) / 4);
  const m = int((5 * e + 2) / 153);
  return {
    day: e - int((153 * m + 2) / 5) + 1,
    month: m + 3 - 12 * int(m / 10),
    year: b * 100 + d - 4800 + int(m / 10),
  };
}

function newMoonDay(k: number): number {
  const T = k / 1236.85;
  const T2 = T * T;
  const T3 = T2 * T;
  const dr = Math.PI / 180;
  let jd1 = 2415020.75933 + 29.53058868 * k + 0.0001178 * T2 - 0.000000155 * T3;
  jd1 += 0.00033 * Math.sin((166.56 + 132.87 * T - 0.009173 * T2) * dr);
  const M = 359.2242 + 29.10535608 * k - 0.0000333 * T2 - 0.00000347 * T3;
  const Mpr = 306.0253 + 385.81691806 * k + 0.0107306 * T2 + 0.00001236 * T3;
  const F = 21.2964 + 390.67050646 * k - 0.0016528 * T2 - 0.00000239 * T3;
  let C1 = (0.1734 - 0.000393 * T) * Math.sin(M * dr) + 0.0021 * Math.sin(2 * dr * M);
  C1 = C1 - 0.4068 * Math.sin(Mpr * dr) + 0.0161 * Math.sin(dr * 2 * Mpr);
  C1 -= 0.0004 * Math.sin(dr * 3 * Mpr);
  C1 = C1 + 0.0104 * Math.sin(dr * 2 * F) - 0.0051 * Math.sin(dr * (M + Mpr));
  C1 = C1 - 0.0074 * Math.sin(dr * (M - Mpr)) + 0.0004 * Math.sin(dr * (2 * F + M));
  C1 = C1 - 0.0004 * Math.sin(dr * (2 * F - M)) - 0.0006 * Math.sin(dr * (2 * F + Mpr));
  C1 = C1 + 0.001 * Math.sin(dr * (2 * F - Mpr)) + 0.0005 * Math.sin(dr * (2 * Mpr + M));
  const deltat =
    T < -11
      ? 0.001 + 0.000839 * T + 0.0002261 * T2 - 0.00000845 * T3 - 0.000000081 * T * T3
      : -0.000278 + 0.000265 * T + 0.000262 * T2;
  return int(jd1 + C1 - deltat + 0.5 + TZ / 24);
}

function sunLongitude(jdn: number): number {
  const T = (jdn - 2451545.5 - TZ / 24) / 36525;
  const T2 = T * T;
  const dr = Math.PI / 180;
  const M = 357.5291 + 35999.0503 * T - 0.0001559 * T2 - 0.00000048 * T * T2;
  const L0 = 280.46645 + 36000.76983 * T + 0.0003032 * T2;
  let DL = (1.9146 - 0.004817 * T - 0.000014 * T2) * Math.sin(dr * M);
  DL = DL + (0.019993 - 0.000101 * T) * Math.sin(dr * 2 * M) + 0.00029 * Math.sin(dr * 3 * M);
  let L = (L0 + DL) * dr;
  L -= Math.PI * 2 * int(L / (Math.PI * 2));
  return int((L / Math.PI) * 6);
}

function lunarMonth11(yy: number): number {
  const off = jdFromDate(31, 12, yy) - 2415021;
  const k = int(off / 29.530588853);
  let nm = newMoonDay(k);
  if (sunLongitude(nm) >= 9) nm = newMoonDay(k - 1);
  return nm;
}

function leapMonthOffset(a11: number): number {
  const k = int((a11 - 2415021.076998695) / 29.530588853 + 0.5);
  let last: number;
  let i = 1;
  let arc = sunLongitude(newMoonDay(k + i));
  do {
    last = arc;
    i++;
    arc = sunLongitude(newMoonDay(k + i));
  } while (arc !== last && i < 14);
  return i - 1;
}

export type LunarDate = { day: number; month: number; year: number; leap: boolean };

/** Đổi dương lịch sang âm lịch Việt Nam. */
export function solarToLunar(dd: number, mm: number, yy: number): LunarDate {
  const dayNumber = jdFromDate(dd, mm, yy);
  const k = int((dayNumber - 2415021.076998695) / 29.530588853);
  let monthStart = newMoonDay(k + 1);
  if (monthStart > dayNumber) monthStart = newMoonDay(k);
  let a11 = lunarMonth11(yy);
  let b11 = a11;
  let lunarYear: number;
  if (a11 >= monthStart) {
    lunarYear = yy;
    a11 = lunarMonth11(yy - 1);
  } else {
    lunarYear = yy + 1;
    b11 = lunarMonth11(yy + 1);
  }
  const day = dayNumber - monthStart + 1;
  const diff = int((monthStart - a11) / 29);
  let leap = false;
  let month = diff + 11;
  if (b11 - a11 > 365) {
    const leapDiff = leapMonthOffset(a11);
    if (diff >= leapDiff) {
      month = diff + 10;
      if (diff === leapDiff) leap = true;
    }
  }
  if (month > 12) month -= 12;
  if (month >= 11 && diff < 4) lunarYear -= 1;
  return { day, month, year: lunarYear, leap };
}

/** Ngày Tết Nguyên Đán (mùng 1 tháng Giêng) của năm âm lịch bắt đầu trong năm dương `yy`. */
export function tetDate(yy: number): SolarDate {
  // Mùng 1 Tết luôn rơi từ 21/1 đến 20/2: tìm ngày đầu tiên có âm lịch 1/1.
  for (let jd = jdFromDate(21, 1, yy); jd <= jdFromDate(20, 2, yy); jd++) {
    const s = jdToDate(jd);
    const l = solarToLunar(s.day, s.month, s.year);
    if (l.day === 1 && l.month === 1 && !l.leap) return s;
  }
  throw new Error(`Không tìm được ngày Tết năm ${yy}`);
}

/** Khoảng Tết Nguyên Đán: từ 23 tháng Chạp (tháng cuối năm cũ, kể cả tháng nhuận) đến hết mùng 7. */
export function tetWindow(yy: number): { start: SolarDate; end: SolarDate } {
  const tet = tetDate(yy);
  const tetJd = jdFromDate(tet.day, tet.month, tet.year);
  const lastDay = jdToDate(tetJd - 1);
  const lastMonthLength = solarToLunar(lastDay.day, lastDay.month, lastDay.year).day; // 29 hoặc 30
  return { start: jdToDate(tetJd - 1 - (lastMonthLength - 23)), end: jdToDate(tetJd + 6) };
}

const CAN = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"];
const CHI = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"];
const CON_GIAP = ["chuột", "trâu", "hổ", "mèo", "rồng", "rắn", "ngựa", "dê", "khỉ", "gà", "chó", "lợn"];

export type ZodiacYear = { name: string; chi: string; animal: string; index: number };

/** Tên năm âm lịch, ví dụ 2027 → Đinh Mùi, con dê. `index` 0 = Tý … 11 = Hợi. */
export function zodiacYear(lunarYear: number): ZodiacYear {
  const index = (((lunarYear + 8) % 12) + 12) % 12;
  const can = CAN[(((lunarYear + 6) % 10) + 10) % 10];
  return { name: `${can} ${CHI[index]}`, chi: CHI[index], animal: CON_GIAP[index], index };
}

/** Ngày hôm nay theo giờ Việt Nam. */
export function todayInVietnam(now: Date = new Date()): SolarDate {
  const parts = new Intl.DateTimeFormat("en-CA", {
    timeZone: "Asia/Ho_Chi_Minh",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).formatToParts(now);
  const get = (type: string) => Number(parts.find((p) => p.type === type)?.value);
  return { day: get("day"), month: get("month"), year: get("year") };
}

function between(d: SolarDate, start: SolarDate, end: SolarDate): boolean {
  const jd = jdFromDate(d.day, d.month, d.year);
  return jd >= jdFromDate(start.day, start.month, start.year) && jd <= jdFromDate(end.day, end.month, end.year);
}

/**
 * Hiệu ứng của một ngày:
 * - Noel 20–26/12: bông tuyết.
 * - Tết Dương lịch 31/12–2/1: pháo hoa.
 * - Tết Nguyên Đán 23 tháng Chạp – mùng 7: pháo hoa và con giáp của năm.
 * - Ngày khác: bong bóng bay nhẹ.
 */
export function seasonOf(d: SolarDate): Season {
  if (d.month === 12 && d.day >= 20 && d.day <= 26) return "noel";
  if ((d.month === 12 && d.day === 31) || (d.month === 1 && d.day <= 2)) return "tet-duong-lich";
  if (d.month <= 2) {
    const w = tetWindow(d.year);
    if (between(d, w.start, w.end)) return "tet-nguyen-dan";
  }
  return "binh-thuong";
}

export const SEASONS: readonly Season[] = ["binh-thuong", "noel", "tet-duong-lich", "tet-nguyen-dan"];
