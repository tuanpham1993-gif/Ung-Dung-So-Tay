import assert from "node:assert/strict";
import { test } from "node:test";

import { givenName, rentalLink } from "./book-status.ts";

test("chủ nhà chưa thiết lập thì vào đăng ký nhà", () => {
  const l = rentalLink({ setupCompleted: false, isOwner: true });
  assert.equal(l.href, "/chu-nha/thiet-lap");
  assert.equal(l.action, "Bắt đầu");
  assert.equal(l.pending, true);
});

test("nhà đã thiết lập thì vào sổ cho thuê", () => {
  assert.equal(rentalLink({ setupCompleted: true, isOwner: true }).href, "/chu-nha/cho-thue");
  assert.equal(rentalLink({ setupCompleted: true, isOwner: false }).href, "/chu-nha/cho-thue");
});

test("người nhà không được đưa vào trang đăng ký nhà", () => {
  const l = rentalLink({ setupCompleted: false, isOwner: false });
  assert.equal(l.href, "/chu-nha/cho-thue");
  assert.equal(l.status, "Chủ nhà đang thiết lập");
});

test("lấy tên gọi là chữ cuối", () => {
  assert.equal(givenName("Phạm Văn Tuấn"), "Tuấn");
  assert.equal(givenName("  Linh "), "Linh");
});
