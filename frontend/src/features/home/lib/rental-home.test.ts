import assert from "node:assert/strict";
import { test } from "node:test";

import type { Collection } from "../../billing/api.ts";
import { notices, periodSteps, summarize, type Facts } from "./rental-home.ts";

const tenant = (over: Record<string, unknown>) => ({
  tenancy_id: 1,
  tenant_name: "A",
  moved_out: false,
  status: "waiting",
  billed: 1_000_000,
  paid: 0,
  owed: 1_000_000,
  invoices: [
    {
      id: 1,
      kind: "monthly",
      status: "sent",
      display_status: "sent",
      total: 1_000_000,
      paid_amount: 0,
      remaining: 1_000_000,
      due_date: null,
    },
  ],
  ...over,
});

const data = {
  period_id: 1,
  start_date: "2026-11-01",
  end_date: "2026-11-30",
  billed: 0,
  paid: 0,
  owed: 0,
  groups: [
    {
      name: "Lầu 1",
      rooms: [
        {
          room_id: 1,
          room_code: "P1",
          room_type: "rental",
          tenants: [tenant({ status: "paid", paid: 1_000_000, owed: 0 })],
        },
        {
          room_id: 2,
          room_code: "P2",
          room_type: "rental",
          tenants: [tenant({ status: "overdue", tenant_name: "B", owed: 3_000_000 })],
        },
        { room_id: 3, room_code: "P3", room_type: "rental", tenants: [] },
        { room_id: 4, room_code: "P4", room_type: "family", tenants: [] },
      ],
    },
  ],
} as unknown as Collection;

test("tóm tắt kỳ: hóa đơn, phòng đã thu đủ, phòng trống, người còn nợ nhiều nhất lên trên", () => {
  const s = summarize(data);
  assert.deepEqual(s.invoices, { total: 2, draft: 0, sum: 2_000_000 });
  assert.deepEqual(s.rooms, { billed: 2, paid: 1 });
  assert.equal(s.rentalRooms, 3); // phòng người nhà không tính
  assert.equal(s.occupied, 2);
  assert.deepEqual(s.empty, ["P3"]);
  assert.deepEqual(
    s.debtors.map((d) => d.room),
    ["P2"],
  );
  assert.deepEqual(s.paidRooms, ["P1"]);
});

const facts = (over: Partial<Facts>): Facts => ({
  readings: { total: 18, filled: 17 },
  hasUtilityBill: false,
  invoices: { total: 8, draft: 3, sum: 23_751_500 },
  rooms: { billed: 8, paid: 2 },
  ...over,
});

test("5 bước của kỳ theo đúng số liệu", () => {
  const steps = periodSteps(facts({}));
  assert.deepEqual(
    steps.map((s) => s.done),
    [false, false, true, false, false],
  );
  assert.equal(steps[0].detail, "17/18 đồng hồ · còn thiếu 1");
  assert.equal(steps[2].detail, "8 hóa đơn · 23.751.500đ");
  assert.equal(steps[3].detail, "Đã gửi 5/8 · còn 3 nháp");
  assert.equal(steps[3].action.label, "Gửi 3 hóa đơn");
  assert.equal(steps[4].detail, "Đã thu đủ 2/8 phòng");
});

test("kỳ chưa có gì: không bước nào xong, không chia cho 0", () => {
  const steps = periodSteps(
    facts({
      readings: { total: 0, filled: 0 },
      invoices: { total: 0, draft: 0, sum: 0 },
      rooms: { billed: 0, paid: 0 },
    }),
  );
  assert.ok(steps.every((s) => !s.done));
  assert.equal(steps[3].detail, "Chưa có hóa đơn để gửi");
  assert.equal(steps[4].detail, "Chưa có phòng nào cần thu");
});

test("không tải được số liệu thì không báo xong và nói rõ", () => {
  const steps = periodSteps(facts({ readings: null, hasUtilityBill: null }));
  assert.equal(steps[0].done, false);
  assert.equal(steps[0].detail, "Chưa đọc được số liệu");
  assert.equal(steps[1].done, false);
});

test("cần để ý: quá hạn, hóa đơn điện lực, báo trả phòng, hóa đơn nháp", () => {
  const list = notices(summarize(data), false, [{ room: "P1", date: "31/12" }]);
  assert.deepEqual(
    list.map((n) => n.title),
    ["P2 quá hạn đóng tiền", "Hóa đơn điện lực chưa nhập", "P1 báo trả phòng ngày 31/12"],
  );
  assert.equal(
    notices(summarize(data), null, []).some((n) => n.title.includes("điện lực")),
    false,
  ); // không biết thì không báo
});
