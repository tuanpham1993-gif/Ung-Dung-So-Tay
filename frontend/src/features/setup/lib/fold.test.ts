// Chạy: npm test
import assert from "node:assert/strict";
import { test } from "node:test";

import { fold } from "./fold.ts";

test("tìm phường không dấu", () => {
  assert.equal(fold("Phường Bến Thành"), "phuong ben thanh");
  assert.equal(fold("Xã Đông Hòa"), "xa dong hoa");
  assert.ok(fold("Phường Sài Gòn").includes(fold("sai gon")));
});
