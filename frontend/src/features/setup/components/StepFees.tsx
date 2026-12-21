"use client";

// Bước 3: bảng phí và loại xe, chọn từ mẫu có sẵn (mẫu chỉ có tên và cách tính, giá do chủ nhà nhập). FR-SET-03, 04, 06.
import { useEffect, useState } from "react";

import { FieldError, FieldLabel } from "@/components/FieldLabel";
import { ApiError } from "@/lib/api";
import { focusFirstError, needed, type Errors } from "@/lib/validate";

import {
  createFee,
  createVehicleType,
  currentPeriodStart,
  listRoomCategories,
  setRoomPrices,
  type FeePreset,
  type FeeTemplate,
  type Room,
  type VehicleType,
} from "../api";
import styles from "../styles/Setup.module.css";
import { money, RENT_PRICES } from "../lib/cycle-choices";
import { MoneyField } from "./MoneyField";
import { SelectField } from "./SelectField";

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
  // Giá gợi ý theo loại phòng (vd Phòng lớn 3.000.000đ) điền sẵn vào giá riêng của phòng, chủ nhà sửa được.
  useEffect(() => {
    listRoomCategories()
      .then((cats) => {
        const byId = new Map(cats.map((c) => [c.id, c.suggested_rent]));
        setRoomPricesState((prev) => {
          const next = { ...prev };
          for (const room of rooms) {
            const rent = room.category_id ? byId.get(room.category_id) : null;
            if (rent && !next[room.id]) next[room.id] = String(rent);
          }
          return next;
        });
      })
      .catch(() => undefined);
  }, [rooms]);
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);
  const [errors, setErrors] = useState<Errors>({});

  const rentRow = rows.find((r) => r.preset.is_rent);
  const rentalRooms = rooms.filter((r) => r.type === "rental");
  const setRow = (i: number, change: Partial<FeeRow>) =>
    setRows(rows.map((r, j) => (j === i ? { ...r, ...change } : r)));

  async function save() {
    const chosen = rows.filter((r) => r.on);
    const found: Errors = {};
    for (const r of chosen) {
      if (NEEDS_PRICE.has(r.preset.calc_method) && !r.preset.is_rent && !r.price) found[`fee:${r.preset.name}`] = needed("đơn giá");
    }
    if (rentRow?.on && !rentRow.price && rentalRooms.some((r) => !roomPrices[r.id])) {
      found[`fee:${rentRow.preset.name}`] = "Nhập giá chung, hoặc nhập giá riêng cho từng phòng bên dưới";
    }
    vehicleRows.forEach((v, i) => {
      if (!v.on) return;
      if (!v.name.trim()) found[`vname:${i}`] = needed("tên loại xe");
      if (!v.price) found[`vprice:${i}`] = needed("giá giữ xe mỗi tháng");
    });
    setErrors(found);
    if (Object.keys(found).length > 0) {
      setError("");
      return focusFirstError();
    }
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
      <p className="form-legend">
        Ô có dấu <span className="req">*</span> là bắt buộc khi bạn đã chọn khoản đó. Khoản nào không thu thì bỏ chọn.
      </p>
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
          {row.on && row.preset.is_rent && (
            <SelectField
              label="Giá chung (đồng/phòng/tháng)"
              value={row.price}
              onChange={(v) => setRow(i, { price: v })}
              choices={RENT_PRICES}
              blankLabel="Mỗi phòng một giá"
              savedLabel={(v) => money(Number(v))}
              hint="Chọn từ 1.000.000đ đến 30.000.000đ. Chọn “Mỗi phòng một giá” nếu các phòng khác giá nhau."
            />
          )}
          {row.on && !row.preset.is_rent && NEEDS_PRICE.has(row.preset.calc_method) && (
            <MoneyField
              label="Đơn giá (đồng)"
              required
              error={errors[`fee:${row.preset.name}`]}
              value={row.price}
              onChange={(v) => setRow(i, { price: v })}
            />
          )}
        </div>
      ))}

      {rentRow?.on && rentalRooms.length > 0 && (
        <div className={styles.group}>
          <p className={styles.groupTitle}>Giá riêng từng phòng (tùy chọn)</p>
          <p className="text-muted">Chỉ nhập phòng có giá khác giá chung.</p>
          {rentalRooms.map((room) => (
            <SelectField
              key={room.id}
              label={room.code}
              value={roomPrices[room.id] ?? ""}
              onChange={(v) => setRoomPricesState({ ...roomPrices, [room.id]: v })}
              choices={RENT_PRICES}
              blankLabel={rentRow.price ? `Giống giá chung (${money(Number(rentRow.price))})` : "Giống giá chung"}
              savedLabel={(v) => money(Number(v))}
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
                <div className="field">
                  <label className="field-label" htmlFor={`vname-${i}`}>
                    <FieldLabel required>Tên loại xe</FieldLabel>
                  </label>
                  <input
                    id={`vname-${i}`}
                    className="input"
                    aria-required
                    aria-invalid={errors[`vname:${i}`] ? true : undefined}
                    placeholder="Ví dụ: Xe máy"
                    value={v.name}
                    onChange={(e) => change({ name: e.target.value })}
                  />
                  <FieldError>{errors[`vname:${i}`]}</FieldError>
                </div>
              ) : (
                <label className={styles.check}>
                  <input type="checkbox" checked={v.on} onChange={(e) => change({ on: e.target.checked })} />
                  <strong>{v.name}</strong>
                </label>
              )}
              {v.on && (
                <MoneyField
                  label="Giá giữ xe mỗi tháng (đồng)"
                  required
                  error={errors[`vprice:${i}`]}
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
