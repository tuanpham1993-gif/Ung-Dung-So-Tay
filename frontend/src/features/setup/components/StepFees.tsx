"use client";

// Bước 3: bảng phí và loại xe, chọn từ mẫu có sẵn (mẫu chỉ có tên và cách tính, giá do chủ nhà nhập). FR-SET-03, 04, 06.
import { useState } from "react";

import { ApiError } from "@/lib/api";

import {
  createFee,
  createVehicleType,
  currentPeriodStart,
  setRoomPrices,
  type FeePreset,
  type FeeTemplate,
  type Room,
  type VehicleType,
} from "../api";
import styles from "../styles/Setup.module.css";
import { MoneyField } from "./MoneyField";

// Cách tính cần đơn giá chung; theo hóa đơn điện lực và theo xe thì không (giá xe nằm ở loại xe, BR-16).
const NEEDS_PRICE = new Set(["meter", "per_person", "per_room", "fixed", "one_time"]);
const COMMON_OFF = new Set(["Điện (đơn giá cố định)", "Nước (theo người)", "Phí vệ sinh chung", "Phí dọn phòng"]);

type FeeRow = { preset: FeePreset; on: boolean; price: string };
type VehicleRow = { name: string; on: boolean; price: string; custom?: boolean };

type Props = {
  presets: FeePreset[];
  vehiclePresets: string[];
  fees: FeeTemplate[];
  vehicles: VehicleType[];
  rooms: Room[];
  onSaved: () => Promise<void>;
  onBack: () => void;
  onNext: () => void;
};

export function StepFees({ presets, vehiclePresets, fees, vehicles, rooms, onSaved, onBack, onNext }: Props) {
  const existing = new Set(fees.map((f) => f.name));
  const existingVehicles = new Set(vehicles.map((v) => v.name));
  const [rows, setRows] = useState<FeeRow[]>(() =>
    presets.filter((p) => !existing.has(p.name)).map((p) => ({ preset: p, on: !COMMON_OFF.has(p.name), price: "" })),
  );
  const [vehicleRows, setVehicleRows] = useState<VehicleRow[]>(() =>
    vehiclePresets.filter((n) => !existingVehicles.has(n)).map((name) => ({ name, on: false, price: "" })),
  );
  const [roomPrices, setRoomPricesState] = useState<Record<number, string>>({});
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);

  const rentRow = rows.find((r) => r.preset.is_rent);
  const rentalRooms = rooms.filter((r) => r.type === "rental");
  const setRow = (i: number, change: Partial<FeeRow>) =>
    setRows(rows.map((r, j) => (j === i ? { ...r, ...change } : r)));

  async function save() {
    const chosen = rows.filter((r) => r.on);
    if (chosen.some((r) => NEEDS_PRICE.has(r.preset.calc_method) && !r.price && !r.preset.is_rent)) {
      return setError("Hãy nhập đơn giá cho các khoản đã chọn");
    }
    if (rentRow?.on && !rentRow.price && rentalRooms.some((r) => !roomPrices[r.id])) {
      return setError("Hãy nhập giá chung hoặc giá riêng cho từng phòng của tiền phòng");
    }
    if (vehicleRows.some((v) => v.on && (!v.price || !v.name.trim())))
      return setError("Hãy nhập tên và giá giữ xe cho các loại xe đã chọn");
    setPending(true);
    setError("");
    try {
      const start = currentPeriodStart();
      for (const { preset, price } of chosen) {
        const fee = await createFee({
          name: preset.name,
          calc_method: preset.calc_method,
          meter_type: preset.meter_type,
          is_rent: preset.is_rent,
          prorate: preset.prorate,
          unit_price: price ? Number(price) : null,
          effective_from: start,
        });
        if (preset.is_rent) {
          // Giá riêng từng phòng: gom các phòng cùng giá thành một lần gọi.
          const groups = new Map<number, number[]>();
          for (const room of rentalRooms) {
            const own = roomPrices[room.id];
            if (own && Number(own) !== Number(price))
              groups.set(Number(own), [...(groups.get(Number(own)) ?? []), room.id]);
          }
          for (const [unit_price, room_ids] of groups)
            await setRoomPrices(fee.id, { unit_price, effective_from: start, room_ids });
        }
      }
      for (const v of vehicleRows.filter((x) => x.on))
        await createVehicleType({ name: v.name.trim(), monthly_price: Number(v.price) });
      await onSaved();
      onNext();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Không lưu được, vui lòng thử lại");
      await onSaved(); // phần đã tạo được hiện ra, lần sau không tạo trùng
    } finally {
      setPending(false);
    }
  }

  return (
    <section className="stack">
      <h2 className="page-title">Bảng phí</h2>
      {fees.length > 0 && <p className="text-muted">Đã có: {fees.map((f) => f.name).join(", ")}.</p>}
      {rows.length === 0 && (
        <p className="text-muted">Đã dùng hết các khoản trong mẫu. Bạn có thể thêm khoản khác ở màn Thiết lập sau.</p>
      )}
      {rows.map((row, i) => (
        <div key={row.preset.name} className={styles.group}>
          <label className={styles.check}>
            <input type="checkbox" checked={row.on} onChange={(e) => setRow(i, { on: e.target.checked })} />
            <span>
              <strong>{row.preset.name}</strong>
              <br />
              <span className="text-muted">{row.preset.hint}</span>
            </span>
          </label>
          {row.on && NEEDS_PRICE.has(row.preset.calc_method) && (
            <MoneyField
              label={row.preset.is_rent ? "Giá chung (đồng/phòng/tháng)" : "Đơn giá (đồng)"}
              value={row.price}
              onChange={(v) => setRow(i, { price: v })}
              hint={row.preset.is_rent ? "Để trống nếu mỗi phòng một giá" : undefined}
            />
          )}
        </div>
      ))}

      {rentRow?.on && rentalRooms.length > 0 && (
        <div className={styles.group}>
          <p className={styles.groupTitle}>Giá riêng từng phòng (tùy chọn)</p>
          <p className="text-muted">Chỉ nhập phòng có giá khác giá chung.</p>
          {rentalRooms.map((room) => (
            <MoneyField
              key={room.id}
              label={room.code}
              value={roomPrices[room.id] ?? ""}
              onChange={(v) => setRoomPricesState({ ...roomPrices, [room.id]: v })}
              placeholder={rentRow.price}
            />
          ))}
        </div>
      )}

      <div className={styles.group}>
        <p className={styles.groupTitle}>Loại xe và giá giữ xe</p>
        {vehicles.length > 0 && <p className="text-muted">Đã có: {vehicles.map((v) => v.name).join(", ")}.</p>}
        {vehicleRows.map((v, i) => {
          const change = (c: Partial<VehicleRow>) =>
            setVehicleRows(vehicleRows.map((x, j) => (j === i ? { ...x, ...c } : x)));
          return (
            <div key={i} className="stack">
              {v.custom ? (
                <input
                  className="input"
                  aria-label="Tên loại xe"
                  placeholder="Tên loại xe"
                  value={v.name}
                  onChange={(e) => change({ name: e.target.value })}
                />
              ) : (
                <label className={styles.check}>
                  <input type="checkbox" checked={v.on} onChange={(e) => change({ on: e.target.checked })} />
                  <strong>{v.name}</strong>
                </label>
              )}
              {v.on && (
                <MoneyField
                  label="Giá giữ xe mỗi tháng (đồng)"
                  value={v.price}
                  onChange={(p) => change({ price: p })}
                />
              )}
            </div>
          );
        })}
        <button
          type="button"
          className={`btn ${styles.btnSecondary}`}
          onClick={() => setVehicleRows([...vehicleRows, { name: "", on: true, price: "", custom: true }])}
        >
          Thêm loại xe khác
        </button>
      </div>

      {error && (
        <p role="alert" className="alert-error">
          {error}
        </p>
      )}
      <div className={styles.nav}>
        <button type="button" className={`btn ${styles.btnSecondary}`} onClick={onBack}>
          Quay lại
        </button>
        <button type="button" className="btn btn-primary" disabled={pending} onClick={save}>
          {pending ? "Đang lưu..." : "Lưu và tiếp tục"}
        </button>
      </div>
    </section>
  );
}
