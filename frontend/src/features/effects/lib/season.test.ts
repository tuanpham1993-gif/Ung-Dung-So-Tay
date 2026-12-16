// Chạy: npm test (node --test, không cần thư viện ngoài).
import assert from "node:assert/strict";
import { test } from "node:test";

import { seasonOf, solarToLunar, tetDate, tetWindow, todayInVietnam, zodiacYear } from "./season.ts";

const d = (day: number, month: number, year: number) => ({ day, month, year });

test("ngày Tết Nguyên Đán theo giờ Việt Nam", () => {
  assert.deepEqual(tetDate(2024), d(10, 2, 2024));
  assert.deepEqual(tetDate(2025), d(29, 1, 2025));
  assert.deepEqual(tetDate(2026), d(17, 2, 2026));
  assert.deepEqual(tetDate(2027), d(6, 2, 2027));
  assert.deepEqual(tetDate(2028), d(26, 1, 2028));
  // Năm Việt Nam khác Trung Quốc một ngày vì lệch múi giờ: phải ra ngày của Việt Nam.
  assert.deepEqual(tetDate(2007), d(17, 2, 2007));
  assert.deepEqual(tetDate(2030), d(2, 2, 2030));
});

test("khoảng Tết từ 23 tháng Chạp đến hết mùng 7", () => {
  assert.deepEqual(tetWindow(2026), { start: d(10, 2, 2026), end: d(23, 2, 2026) });
  assert.deepEqual(tetWindow(2027), { start: d(30, 1, 2027), end: d(12, 2, 2027) });
  assert.deepEqual(solarToLunar(30, 1, 2027), { day: 23, month: 12, year: 2026, leap: false });
});

test("con giáp của năm", () => {
  assert.equal(zodiacYear(2027).name, "Đinh Mùi");
  assert.equal(zodiacYear(2027).animal, "dê");
  assert.equal(zodiacYear(2026).name, "Bính Ngọ");
  assert.equal(zodiacYear(2023).animal, "mèo"); // Việt Nam: Mão là mèo, không phải thỏ
});

test("Noel 20–26/12, kể cả hai ngày biên", () => {
  assert.equal(seasonOf(d(19, 12, 2026)), "binh-thuong");
  assert.equal(seasonOf(d(20, 12, 2026)), "noel");
  assert.equal(seasonOf(d(26, 12, 2026)), "noel");
  assert.equal(seasonOf(d(27, 12, 2026)), "binh-thuong");
});

test("Tết Dương lịch 31/12–2/1, vắt qua năm mới", () => {
  assert.equal(seasonOf(d(30, 12, 2026)), "binh-thuong");
  assert.equal(seasonOf(d(31, 12, 2026)), "tet-duong-lich");
  assert.equal(seasonOf(d(1, 1, 2027)), "tet-duong-lich");
  assert.equal(seasonOf(d(2, 1, 2027)), "tet-duong-lich");
  assert.equal(seasonOf(d(3, 1, 2027)), "binh-thuong");
});

test("Tết Nguyên Đán 2027: 30/1 đến 12/2", () => {
  assert.equal(seasonOf(d(29, 1, 2027)), "binh-thuong");
  assert.equal(seasonOf(d(30, 1, 2027)), "tet-nguyen-dan");
  assert.equal(seasonOf(d(6, 2, 2027)), "tet-nguyen-dan");
  assert.equal(seasonOf(d(12, 2, 2027)), "tet-nguyen-dan");
  assert.equal(seasonOf(d(13, 2, 2027)), "binh-thuong");
});

test("ngày hôm nay lấy theo giờ Việt Nam, không theo giờ máy", () => {
  // 19/12 17:30 UTC đã là 20/12 00:30 ở Việt Nam: phải bật Noel.
  const now = new Date(Date.UTC(2026, 11, 19, 17, 30));
  assert.deepEqual(todayInVietnam(now), d(20, 12, 2026));
  assert.equal(seasonOf(todayInVietnam(now)), "noel");
});
