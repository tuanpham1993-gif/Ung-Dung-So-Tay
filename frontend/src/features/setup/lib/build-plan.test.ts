// Chạy: npm test
import assert from "node:assert/strict";
import { test } from "node:test";

import { buildPlan, LIMITS } from "./build-plan.ts";

test("nhà nhiều lầu có tầng trệt cho thuê mặt bằng", () => {
  const plan = buildPlan({ kind: "multi_floor", floors: [3, 3, 2], ground: { use: "shop", rooms: 1 } });
  const floors = plan.buildings[0].floors;
  assert.deepEqual(
    floors.map((f) => f.name),
    ["Tầng trệt", "Lầu 1", "Lầu 2", "Lầu 3"],
  );
  assert.deepEqual(floors[0].rooms, [{ code: "Mặt bằng", type: "rental", shop: true }]);
  assert.deepEqual(
    floors[3].rooms.map((r) => r.code),
    ["P7", "P8"],
  );
  assert.equal(plan.total, 9);
});

test("tầng trệt chủ nhà ở là phòng người nhà; nhiều mặt bằng được đánh số", () => {
  const home = buildPlan({ kind: "multi_floor", floors: [2], ground: { use: "home", rooms: 1 } });
  assert.deepEqual(home.buildings[0].floors[0].rooms, [{ code: "Nhà chủ", type: "family" }]);
  const shops = buildPlan({ kind: "multi_floor", floors: [1], ground: { use: "shop", rooms: 2 } });
  assert.deepEqual(
    shops.buildings[0].floors[0].rooms.map((r) => r.code),
    ["Mặt bằng 1", "Mặt bằng 2"],
  );
});

test("lầu 0 phòng bị bỏ qua, vượt giới hạn bị cắt", () => {
  const plan = buildPlan({ kind: "multi_floor", floors: [0, 2, 99], ground: null });
  assert.deepEqual(
    plan.buildings[0].floors.map((f) => [f.name, f.rooms.length]),
    [
      ["Lầu 2", 2],
      ["Lầu 3", LIMITS.roomsPerGroup],
    ],
  );
  assert.equal(buildPlan({ kind: "multi_floor", floors: [0, 0], ground: null }).total, 0);
});

test("dãy trọ: đặt tên A1 hoặc 101; một dãy thì không tạo cấp dãy", () => {
  const two = buildPlan({ kind: "row_house", rows: [3, 2], naming: "letter" });
  assert.deepEqual(
    two.buildings.map((b) => [b.name, b.floors[0].rooms.map((r) => r.code).join(",")]),
    [
      ["Dãy A", "A1,A2,A3"],
      ["Dãy B", "B1,B2"],
    ],
  );
  const numbered = buildPlan({ kind: "row_house", rows: [2, 2], naming: "number" });
  assert.deepEqual(
    numbered.buildings.flatMap((b) => b.floors[0].rooms.map((r) => r.code)),
    ["101", "102", "201", "202"],
  );
  const one = buildPlan({ kind: "row_house", rows: [4], naming: "letter" });
  assert.equal(one.buildings[0].name, null);
  assert.equal(one.total, 4);
});
