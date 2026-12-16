"use client";

// Đăng ký nhà, bước 3: dựng lầu hoặc dãy bằng nút +/−, có hình xem trước (F02, ảnh duyệt 16/12/2026).
// Nhà nhiều lầu có tầng trệt: cho thuê mặt bằng, phòng cho thuê hoặc chủ nhà ở (anh Tuấn: hay cho thuê mặt bằng).
import { useState } from "react";

import { FieldError } from "@/components/FieldLabel";
import { Icon } from "@/components/ui/icons";
import { ApiError } from "@/lib/api";

import { bulkStructure, createRoomCategory, listRoomCategories, type HouseKind } from "../api";
import {
  buildPlan,
  GROUND_USE_LABELS,
  LIMITS,
  SHOP_CATEGORY,
  type BuildInput,
  type GroundUse,
  type Plan,
} from "../lib/build-plan";
import styles from "../styles/Register.module.css";

function Stepper({
  label,
  value,
  min,
  max,
  onChange,
}: {
  label: string;
  value: number;
  min: number;
  max: number;
  onChange: (n: number) => void;
}) {
  return (
    <span className={styles.stepper}>
      <button
        type="button"
        className={styles.stepBtn}
        aria-label={`Bớt ${label}`}
        disabled={value <= min}
        onClick={() => onChange(value - 1)}
      >
        −
      </button>
      <span className={styles.stepValue} aria-live="polite" aria-label={`${label}: ${value}`}>
        {value}
      </span>
      <button
        type="button"
        className={styles.stepBtn}
        aria-label={`Thêm ${label}`}
        disabled={value >= max}
        onClick={() => onChange(value + 1)}
      >
        +
      </button>
    </span>
  );
}

function Line({ name, sub, children }: { name: string; sub?: string; children: React.ReactNode }) {
  return (
    <div className={styles.line}>
      <span className={styles.lineName}>
        {name}
        {sub ? <small>{sub}</small> : null}
      </span>
      {children}
    </div>
  );
}

function Preview({ plan, kind }: { plan: Plan; kind: HouseKind }) {
  if (kind === "row_house")
    return (
      <div className={styles.preview}>
        <p className={styles.previewTitle}>Xem trước · {plan.total} phòng</p>
        {plan.buildings.map((b, i) => (
          <div key={i}>
            {i > 0 ? <div className={styles.yard} /> : null}
            <div className={styles.rowWrap}>
              <em>
                {b.name ?? "Dãy phòng"} · {b.floors[0].rooms.length} phòng
              </em>
              <div className={styles.rowCells}>
                {b.floors[0].rooms.map((r) => (
                  <span key={r.code}>{r.code}</span>
                ))}
              </div>
            </div>
          </div>
        ))}
      </div>
    );
  const floors = [...plan.buildings[0].floors].reverse(); // lầu cao ở trên, trệt ở dưới
  return (
    <div className={styles.preview}>
      <p className={styles.previewTitle}>Xem trước · {plan.total} phòng</p>
      <div className={styles.building}>
        <div className={styles.roof} />
        {floors.map((f) => (
          <div key={f.name} className={styles.floor}>
            <i>{f.name === "Tầng trệt" ? "Trệt" : f.name}</i>
            {f.rooms.map((r) => (
              <span
                key={r.code}
                className={`${styles.cell} ${r.shop ? styles.cellShop : ""} ${r.type === "family" ? styles.cellHome : ""}`}
              >
                {f.rooms.length > 4 ? "" : r.code}
              </span>
            ))}
          </div>
        ))}
        <div className={styles.ground} />
      </div>
    </div>
  );
}

type Props = { kind: HouseKind; onDone: () => Promise<void> };

export function StepBuild({ kind, onDone }: Props) {
  const [floors, setFloors] = useState<number[]>([3, 3, 3]);
  const [hasGround, setHasGround] = useState(false);
  const [groundUse, setGroundUse] = useState<GroundUse | null>(null);
  const [groundRooms, setGroundRooms] = useState(1);
  const [rows, setRows] = useState<number[]>([8]);
  const [naming, setNaming] = useState<"letter" | "number">("letter");
  const [errors, setErrors] = useState<{ ground?: string; total?: string }>({});
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);

  const input: BuildInput =
    kind === "row_house"
      ? { kind, rows, naming }
      : { kind: "multi_floor", floors, ground: hasGround && groundUse ? { use: groundUse, rooms: groundRooms } : null };
  const plan = buildPlan(input);

  const resize = (list: number[], n: number, fill: number) =>
    n > list.length ? [...list, ...Array(n - list.length).fill(fill)] : list.slice(0, n);

  async function create() {
    const found: typeof errors = {};
    if (kind === "multi_floor" && hasGround && !groundUse) found.ground = "Chọn tầng trệt dùng làm gì";
    if (plan.total === 0) found.total = "Nhà cần ít nhất một phòng";
    setErrors(found);
    if (Object.keys(found).length) return;
    setPending(true);
    setError("");
    try {
      let shopId: number | null = null;
      if (plan.buildings.some((b) => b.floors.some((f) => f.rooms.some((r) => r.shop)))) {
        const cats = await listRoomCategories();
        shopId =
          cats.find((c) => c.name === SHOP_CATEGORY)?.id ?? (await createRoomCategory({ name: SHOP_CATEGORY })).id;
      }
      await bulkStructure({
        buildings: plan.buildings.map((b) => ({
          name: b.name,
          floors: b.floors.map((f) => ({
            name: f.name,
            rooms: f.rooms.map((r) => ({ code: r.code, type: r.type, category_id: r.shop ? shopId : null })),
          })),
        })),
      });
      await onDone();
    } catch (e) {
      setError(
        e instanceof ApiError ? e.message : "Chưa lưu được, kiểm tra mạng rồi thử lại. Dữ liệu vẫn còn trên màn hình.",
      );
    } finally {
      setPending(false);
    }
  }

  return (
    <section className="stack">
      <h2 className={styles.title}>
        {kind === "row_house" ? "Khu trọ có mấy dãy, mỗi dãy mấy phòng?" : "Nhà có mấy lầu, mỗi lầu mấy phòng?"}
      </h2>
      {kind === "row_house" ? (
        <div className={styles.panel} style={{ gap: "0.375rem" }}>
          <Line name="Số dãy">
            <Stepper
              label="dãy"
              value={rows.length}
              min={1}
              max={LIMITS.rowsMax}
              onChange={(n) => setRows(resize(rows, n, 6))}
            />
          </Line>
          {rows.map((count, i) => (
            <Line key={i} name={`Dãy ${String.fromCharCode(65 + i)}`} sub="phòng">
              <Stepper
                label={`phòng dãy ${String.fromCharCode(65 + i)}`}
                value={count}
                min={0}
                max={LIMITS.roomsPerGroup}
                onChange={(n) => setRows(rows.map((c, j) => (j === i ? n : c)))}
              />
            </Line>
          ))}
          <Line name="Đặt tên phòng" sub="A1, A2… hoặc 101, 102…">
            <span className={styles.seg} style={{ gridTemplateColumns: "1fr 1fr", width: "9.5rem" }}>
              <button
                type="button"
                className={styles.segBtn}
                aria-pressed={naming === "letter"}
                onClick={() => setNaming("letter")}
              >
                A1
              </button>
              <button
                type="button"
                className={styles.segBtn}
                aria-pressed={naming === "number"}
                onClick={() => setNaming("number")}
              >
                101
              </button>
            </span>
          </Line>
        </div>
      ) : (
        <div className={styles.panel} style={{ gap: "0.375rem" }}>
          <Line name="Số lầu" sub="không tính tầng trệt">
            <Stepper
              label="lầu"
              value={floors.length}
              min={hasGround ? 0 : 1}
              max={LIMITS.floors}
              onChange={(n) => setFloors(resize(floors, n, 3))}
            />
          </Line>
          <label className={styles.switchRow}>
            <span className={styles.lineName}>
              Có tầng trệt
              <small>Tầng dưới cùng, hay cho thuê mặt bằng</small>
            </span>
            <input type="checkbox" checked={hasGround} onChange={(e) => setHasGround(e.target.checked)} />
          </label>
          {hasGround ? (
            <div className={styles.groundUses} role="group" aria-label="Tầng trệt dùng làm gì">
              <div className={styles.seg}>
                {(Object.keys(GROUND_USE_LABELS) as GroundUse[]).map((u) => (
                  <button
                    key={u}
                    type="button"
                    className={styles.segBtn}
                    aria-pressed={groundUse === u}
                    onClick={() => setGroundUse(u)}
                  >
                    {GROUND_USE_LABELS[u]}
                  </button>
                ))}
              </div>
              <FieldError>{errors.ground}</FieldError>
              {groundUse && groundUse !== "home" ? (
                <Line name="Tầng trệt" sub={groundUse === "shop" ? "số mặt bằng" : "phòng cho thuê"}>
                  <Stepper
                    label="phòng tầng trệt"
                    value={groundRooms}
                    min={1}
                    max={LIMITS.roomsPerGroup}
                    onChange={setGroundRooms}
                  />
                </Line>
              ) : null}
            </div>
          ) : null}
          {floors
            .map((count, i) => (
              <Line key={i} name={`Lầu ${i + 1}`} sub="phòng cho thuê">
                <Stepper
                  label={`phòng lầu ${i + 1}`}
                  value={count}
                  min={0}
                  max={LIMITS.roomsPerGroup}
                  onChange={(n) => setFloors(floors.map((c, j) => (j === i ? n : c)))}
                />
              </Line>
            ))
            .reverse()}
        </div>
      )}
      <Preview plan={plan} kind={kind} />
      <FieldError>{errors.total}</FieldError>
      <p className={styles.note}>
        <Icon name="alert-circle" />
        Tên phòng đặt lại sau được, có thể đặt theo tên người thuê.
      </p>
      {error ? (
        <p role="alert" className="alert-error">
          {error}
        </p>
      ) : null}
      <button type="button" className={`btn btn-primary ${styles.cta}`} disabled={pending} onClick={create}>
        {pending ? "Đang tạo nhà..." : "Tạo nhà"}
      </button>
    </section>
  );
}
