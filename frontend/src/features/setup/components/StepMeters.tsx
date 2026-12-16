"use client";

// Bước 4: đồng hồ điện nước. Mỗi phòng một đồng hồ riêng, không có đồng hồ, hoặc có đồng hồ chung. FR-SET-05, BR-09, BR-13.
import { useState } from "react";

import { FieldError } from "@/components/FieldLabel";
import { ApiError } from "@/lib/api";
import { focusFirstError, type Errors } from "@/lib/validate";

import {
  createMeter,
  updateHousehold,
  type FeeTemplate,
  type Household,
  type Meter,
  type MeterType,
  type Room,
} from "../api";
import styles from "../styles/Setup.module.css";
import { MoneyField } from "./MoneyField";

type Mode = "private" | "none";
type Shared = { on: boolean; roomIds: number[]; split: "equal" | "by_people" };
const LABEL: Record<MeterType, string> = { electric: "Điện", water: "Nước" };

type Props = {
  household: Household;
  rooms: Room[];
  fees: FeeTemplate[];
  meters: Meter[];
  onSaved: () => Promise<void>;
  onBack: () => void;
  onNext: () => void;
};

export function StepMeters({ household, rooms, fees, meters, onSaved, onBack, onNext }: Props) {
  const rental = rooms.filter((r) => r.type === "rental");
  const [mode, setMode] = useState<Record<MeterType, Mode>>({ electric: "private", water: "private" });
  const [shared, setShared] = useState<Record<MeterType, Shared>>({
    electric: { on: false, roomIds: [], split: "equal" },
    water: { on: false, roomIds: [], split: "equal" },
  });
  const [pricing, setPricing] = useState<"fixed" | "utility_bill">("utility_bill");
  const [maxPrice, setMaxPrice] = useState(String(household.electricity_max_unit_price ?? ""));
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);
  const [errors, setErrors] = useState<Errors>({});

  const hasFee = (method: string) => fees.some((f) => f.meter_type === "electric" && f.calc_method === method);
  const feeWarning =
    pricing === "fixed" && !hasFee("meter")
      ? "Bạn chưa chọn khoản 'Điện (đơn giá cố định)' ở bước bảng phí."
      : pricing === "utility_bill" && !hasFee("utility_bill_split")
        ? "Bạn chưa chọn khoản 'Điện' chia theo hóa đơn điện lực ở bước bảng phí."
        : "";

  function toggleRoom(type: MeterType, id: number) {
    const cur = shared[type].roomIds;
    setShared({
      ...shared,
      [type]: { ...shared[type], roomIds: cur.includes(id) ? cur.filter((x) => x !== id) : [...cur, id] },
    });
  }

  async function save() {
    const found: Errors = {};
    for (const type of ["electric", "water"] as MeterType[]) {
      if (shared[type].on && shared[type].roomIds.length === 0)
        found[type] = `Chọn ít nhất một phòng dùng đồng hồ chung ${LABEL[type].toLowerCase()}`;
    }
    setErrors(found);
    if (Object.keys(found).length > 0) return focusFirstError();
    setPending(true);
    setError("");
    try {
      for (const type of ["electric", "water"] as MeterType[]) {
        const sharedRooms = shared[type].on ? shared[type].roomIds : [];
        const taken = new Set(
          meters.filter((m) => m.active && m.meter_type === type).flatMap((m) => m.rooms.map((r) => r.room_id)),
        );
        const price = type === "electric" ? pricing : "fixed";
        if (shared[type].on && sharedRooms.length > 0) {
          await createMeter({
            name: `${LABEL[type]} chung`,
            meter_type: type,
            kind: "shared",
            split_method: shared[type].split,
            pricing_mode: price,
            rooms: sharedRooms.map((room_id) => ({ room_id })),
          });
        }
        if (mode[type] === "private") {
          for (const room of rental) {
            if (taken.has(room.id) || sharedRooms.includes(room.id)) continue;
            await createMeter({
              name: `${LABEL[type]} ${room.code}`,
              meter_type: type,
              kind: "private",
              pricing_mode: price,
              rooms: [{ room_id: room.id }],
            });
          }
        }
      }
      await updateHousehold({ electricity_max_unit_price: pricing === "fixed" && maxPrice ? Number(maxPrice) : null });
      await onSaved();
      onNext();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Không lưu được, vui lòng thử lại");
      await onSaved();
    } finally {
      setPending(false);
    }
  }

  return (
    <section className="stack">
      <h2 className="page-title">Đồng hồ điện nước</h2>
      <p className="form-legend">
        Bước này chỉ bắt buộc khi bạn chọn đồng hồ chung: phải chọn ít nhất một phòng (ô màu đỏ nếu thiếu).
      </p>
      {meters.length > 0 && (
        <p className="text-muted">Đã có {meters.length} đồng hồ. Các phòng đã gắn đồng hồ sẽ được giữ nguyên.</p>
      )}
      {(["electric", "water"] as MeterType[]).map((type) => (
        <div key={type} className={styles.group}>
          <p className={styles.groupTitle}>{LABEL[type]}</p>
          <label className={styles.check}>
            <input
              type="radio"
              name={`mode-${type}`}
              checked={mode[type] === "private"}
              onChange={() => setMode({ ...mode, [type]: "private" })}
            />
            Mỗi phòng cho thuê một đồng hồ riêng
          </label>
          <label className={styles.check}>
            <input
              type="radio"
              name={`mode-${type}`}
              checked={mode[type] === "none"}
              onChange={() => setMode({ ...mode, [type]: "none" })}
            />
            Không có đồng hồ{type === "water" ? " (tính theo người hoặc theo phòng)" : ""}
          </label>
          <label className={styles.check}>
            <input
              type="checkbox"
              checked={shared[type].on}
              onChange={(e) => setShared({ ...shared, [type]: { ...shared[type], on: e.target.checked } })}
            />
            Có đồng hồ chung cho một số phòng
          </label>
          {shared[type].on && (
            <div className="stack">
              <select
                className={styles.select}
                aria-label="Cách chia"
                value={shared[type].split}
                onChange={(e) =>
                  setShared({ ...shared, [type]: { ...shared[type], split: e.target.value as "equal" | "by_people" } })
                }
              >
                <option value="equal">Chia đều cho các phòng</option>
                <option value="by_people">Chia theo số người</option>
              </select>
              {rooms.map((r, i) => (
                <label key={r.id} className={styles.check}>
                  <input
                    type="checkbox"
                    aria-invalid={i === 0 && errors[type] ? true : undefined}
                    checked={shared[type].roomIds.includes(r.id)}
                    onChange={() => toggleRoom(type, r.id)}
                  />
                  {r.code}
                </label>
              ))}
              <FieldError>{errors[type]}</FieldError>
            </div>
          )}
        </div>
      ))}

      <div className={styles.group}>
        <p className={styles.groupTitle}>Cách tính tiền điện</p>
        <label className={styles.check}>
          <input
            type="radio"
            name="pricing"
            checked={pricing === "utility_bill"}
            onChange={() => setPricing("utility_bill")}
          />
          <span>
            Chia theo hóa đơn điện lực (khuyến nghị)
            <br />
            <span className="text-muted">Mỗi tháng bạn nhập hóa đơn điện lực, app tính đơn giá bình quân.</span>
          </span>
        </label>
        <label className={styles.check}>
          <input type="radio" name="pricing" checked={pricing === "fixed"} onChange={() => setPricing("fixed")} />
          <span>
            Đơn giá cố định
            <br />
            <span className="text-muted">Bạn tự đặt giá mỗi số điện.</span>
          </span>
        </label>
        {pricing === "fixed" && (
          <MoneyField
            label="Mức giá điện tối đa theo hướng dẫn của điện lực (đồng/số)"
            value={maxPrice}
            optional
            onChange={setMaxPrice}
            hint="Tùy chọn. App chỉ cảnh báo khi đơn giá vượt mức này."
          />
        )}
        {feeWarning && <p className="field-warn">{feeWarning}</p>}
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
