// Sinh cây lầu/dãy/phòng từ lựa chọn ở bước "Dựng nhà" (F02, 16/12/2026). Hàm thuần, test ở build-plan.test.ts.
// Kết quả gửi lên POST /households/current/structure/bulk một lần (máy chủ tạo cả nhà trong một giao dịch).

export const LIMITS = { floors: 30, rowsMax: 20, roomsPerGroup: 50 } as const;

/** Tầng trệt dùng làm gì: cho thuê mặt bằng, phòng cho thuê, hay chủ nhà ở. */
export type GroundUse = "shop" | "rental" | "home";
export const GROUND_USE_LABELS: Record<GroundUse, string> = {
  shop: "Cho thuê mặt bằng",
  rental: "Phòng cho thuê",
  home: "Chủ nhà ở",
};
export const SHOP_CATEGORY = "Mặt bằng";

export type FloorsInput = { kind: "multi_floor"; floors: number[]; ground: { use: GroundUse; rooms: number } | null };
export type RowsInput = { kind: "row_house"; rows: number[]; naming: "letter" | "number" };
export type BuildInput = FloorsInput | RowsInput;

export type PlanRoom = { code: string; type: "rental" | "family"; shop?: boolean };
export type PlanFloor = { name: string | null; rooms: PlanRoom[] };
export type Plan = { buildings: { name: string | null; floors: PlanFloor[] }[]; total: number };

const clamp = (n: number, max: number) => Math.max(0, Math.min(max, Math.floor(n)));

function groundFloor(ground: NonNullable<FloorsInput["ground"]>): PlanFloor {
  const n = Math.max(1, clamp(ground.rooms, LIMITS.roomsPerGroup));
  const rooms: PlanRoom[] = Array.from({ length: n }, (_, i) => {
    if (ground.use === "shop")
      return { code: n > 1 ? `${SHOP_CATEGORY} ${i + 1}` : SHOP_CATEGORY, type: "rental", shop: true };
    if (ground.use === "home") return { code: n > 1 ? `Nhà chủ ${i + 1}` : "Nhà chủ", type: "family" };
    return { code: `T${i + 1}`, type: "rental" };
  });
  return { name: "Tầng trệt", rooms };
}

export function buildPlan(input: BuildInput): Plan {
  if (input.kind === "multi_floor") {
    const floors: PlanFloor[] = [];
    if (input.ground) floors.push(groundFloor(input.ground));
    let n = 0;
    input.floors.slice(0, LIMITS.floors).forEach((count, i) => {
      const rooms = Array.from({ length: clamp(count, LIMITS.roomsPerGroup) }, () => ({
        code: `P${++n}`,
        type: "rental" as const,
      }));
      if (rooms.length) floors.push({ name: `Lầu ${i + 1}`, rooms });
    });
    return { buildings: [{ name: null, floors }], total: floors.reduce((s, f) => s + f.rooms.length, 0) };
  }
  const rows = input.rows.slice(0, LIMITS.rowsMax).map((c) => clamp(c, LIMITS.roomsPerGroup));
  const single = rows.length === 1;
  const buildings = rows
    .map((count, r) => {
      const letter = String.fromCharCode(65 + r);
      const rooms = Array.from({ length: count }, (_, i) => ({
        code: input.naming === "letter" ? `${letter}${i + 1}` : String((r + 1) * 100 + i + 1),
        type: "rental" as const,
      }));
      return { name: single ? null : `Dãy ${letter}`, floors: [{ name: null, rooms }] };
    })
    .filter((b) => b.floors[0].rooms.length > 0);
  return { buildings, total: buildings.reduce((s, b) => s + b.floors[0].rooms.length, 0) };
}
