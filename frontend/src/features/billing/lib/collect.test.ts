import assert from "node:assert/strict";
import { test } from "node:test";

import { amountError, newIdempotencyKey, openInvoices, parseAmount } from "./collect.ts";

const inv = (status: "draft" | "sent" | "partially_paid" | "paid", remaining: number) => ({
  id: 1,
  kind: "monthly" as const,
  status,
  display_status: status,
  total: 0,
  paid_amount: 0,
  remaining,
  due_date: null,
});

test("chỉ còn hóa đơn đã gửi chưa thu đủ, kể cả hóa đơn trả lại", () => {
  const list = [inv("draft", 100), inv("paid", 0), inv("sent", 500), inv("sent", -50)];
  assert.deepEqual(
    openInvoices(list).map((i) => i.remaining),
    [500, -50],
  );
});

test("đọc số tiền gõ có dấu chấm, khoảng trắng", () => {
  assert.equal(parseAmount("3.000.000"), 3_000_000);
  assert.equal(parseAmount(" 692 000 đ"), 692_000);
  assert.equal(parseAmount(""), null);
});

test("chặn số 0 và số lớn hơn còn lại, hóa đơn trả lại so theo trị tuyệt đối", () => {
  assert.equal(amountError(null, 500), "Nhập số tiền");
  assert.equal(amountError(0, 500), "Nhập số tiền");
  assert.equal(amountError(500, 500), "");
  assert.match(amountError(600, 500), /Lớn hơn số còn lại 500đ/);
  assert.equal(amountError(50_000, -50_000), "");
});

test("mã chống trùng mỗi lần một khác, chỉ có chữ và số", () => {
  const a = newIdempotencyKey();
  assert.notEqual(a, newIdempotencyKey());
  assert.match(a, /^[A-Za-z0-9]{8,64}$/);
});
