import assert from "node:assert/strict";
import { test } from "node:test";

import {
  CLEANING_FEES,
  exitFeeChoices,
  MIN_STAY_MONTHS,
  NOTICE_DAYS,
  PENALTY_PERCENTS,
  range,
  RENT_PRICES,
} from "./cycle-choices.ts";

const values = (c: { value: string }[]) => c.map((x) => x.value);

test("các dãy chọn đúng khoảng chủ dự án yêu cầu", () => {
  assert.equal(NOTICE_DAYS.length, 30);
  assert.deepEqual([NOTICE_DAYS[0].value, NOTICE_DAYS[29].value], ["1", "30"]);
  assert.deepEqual([MIN_STAY_MONTHS[0].value, MIN_STAY_MONTHS[11].value], ["1", "12"]);
  assert.deepEqual(values(PENALTY_PERCENTS), ["20", "50", "70", "100"]);
  assert.deepEqual([CLEANING_FEES[0].value, CLEANING_FEES.at(-1)?.value], ["100000", "500000"]);
});

test("mức chỉ trừ: từ 300.000đ đến giá phòng, giá phòng là mức cuối", () => {
  assert.deepEqual(values(exitFeeChoices(1_000_000)), [
    "300000",
    "400000",
    "500000",
    "600000",
    "700000",
    "800000",
    "900000",
    "1000000",
  ]);
  assert.deepEqual(values(exitFeeChoices(2_550_000)).slice(-2), ["2500000", "2550000"]); // giá phòng lẻ vẫn có mặt
});

test("chưa có giá phòng hoặc giá phòng nhỏ hơn 300.000đ thì chỉ còn mức tối thiểu", () => {
  assert.deepEqual(values(exitFeeChoices(0)), ["300000"]);
  assert.deepEqual(values(exitFeeChoices(250_000)), ["300000"]);
  assert.deepEqual(values(exitFeeChoices(300_000)), ["300000"]);
});

test("range không sinh số vượt giới hạn", () => {
  assert.deepEqual(range(1, 3), [1, 2, 3]);
  assert.deepEqual(range(10, 5), []);
  assert.deepEqual(range(0, 100, 50), [0, 50, 100]);
});

test("giá phòng chọn từ 1 triệu đến 30 triệu, bước 100.000đ", () => {
  assert.equal(RENT_PRICES.length, 291);
  assert.deepEqual([RENT_PRICES[0].value, RENT_PRICES.at(-1)?.value], ["1000000", "30000000"]);
  assert.ok(RENT_PRICES.some((c) => c.value === "2800000" && c.label.startsWith("2.800.000")));
});
