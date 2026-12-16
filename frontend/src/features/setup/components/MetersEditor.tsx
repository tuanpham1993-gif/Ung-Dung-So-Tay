"use client";

import { useCallback, useEffect, useState } from "react";

import { FieldError, FieldLabel } from "@/components/FieldLabel";
import { ApiError } from "@/lib/api";
import { focusFirstError, requireFields, type Errors } from "@/lib/validate";

import { listAllMeters, setMeterRooms, updateMeter, type Meter, type Room } from "../api";
import editStyles from "../styles/Edit.module.css";
import styles from "../styles/Setup.module.css";
import { useSave } from "./useSave";

const SPLIT_LABELS = { equal: "Chia đều", by_people: "Chia theo số người", by_ratio: "Chia theo tỉ lệ" } as const;
const TOTAL_BP = 10_000; // 100% tính theo phần vạn
const bpToPercent = (bp: number | null) => (bp === null ? "" : String(bp / 100));

function MeterItem({ meter, rooms, onChanged }: { meter: Meter; rooms: Room[]; onChanged: () => Promise<void> }) {
  const [open, setOpen] = useState(false);
  const [name, setName] = useState(meter.name);
  const [initial, setInitial] = useState(String(meter.initial_reading));
  const [pricing, setPricing] = useState(meter.pricing_mode);
  const [split, setSplit] = useState(meter.split_method ?? "equal");
  const [assigned, setAssigned] = useState<Record<number, string>>(
    Object.fromEntries(meter.rooms.map((r) => [r.room_id, bpToPercent(r.ratio_bp)])),
  );
  const [errors, setErrors] = useState<Errors>({});
  const save = useSave();
  const roomSave = useSave();
  const shared = meter.kind === "shared";
  const usable = rooms.filter((r) => r.type !== "inactive");
  const ids = Object.keys(assigned).map(Number);
  const percentSum = ids.reduce((sum, id) => sum + (Number(assigned[id]) || 0), 0);

  function toggleRoom(id: number, on: boolean) {
    if (!on) {
      return setAssigned(Object.fromEntries(Object.entries(assigned).filter(([key]) => Number(key) !== id)));
    }
    // Đồng hồ riêng chỉ gắn một phòng: chọn phòng khác thì thay phòng cũ.
    setAssigned(shared ? { ...assigned, [id]: "" } : { [id]: "" });
  }

  async function saveRooms() {
    const byRatio = shared && split === "by_ratio";
    const items = ids.map((id) => ({
      room_id: id,
      ...(byRatio ? { ratio_bp: Math.round(Number(assigned[id]) * 100) } : {}),
    }));
    if (byRatio && ids.some((id) => !assigned[id])) {
      setErrors({ ratio: "Nhập tỉ lệ cho các phòng đã chọn" });
      return focusFirstError();
    }
    setErrors({});
    if (byRatio && Math.round(percentSum * 100) !== TOTAL_BP) return roomSave.run(async () => {
      throw new ApiError(400, `Tỉ lệ các phòng phải đủ 100% (đang là ${percentSum}%)`);
    });
    if (await roomSave.run(() => setMeterRooms(meter.id, items), "Đã lưu danh sách phòng")) await onChanged();
  }

  return (
    <div className={`${editStyles.item} ${meter.active ? "" : editStyles.itemOff}`}>
      <div className={editStyles.itemHead}>
        <div>
          <p className={editStyles.itemName}>{meter.name}</p>
          <p className="text-muted">
            {meter.meter_type === "electric" ? "Điện" : "Nước"} · {shared ? "đồng hồ chung" : "đồng hồ riêng"}
            {meter.active ? "" : " · đang ngưng"}
          </p>
        </div>
        <button type="button" className={`btn ${styles.btnSecondary}`} onClick={() => setOpen(!open)}>
          {open ? "Đóng" : "Sửa"}
        </button>
      </div>
      {open && (
        <div className="stack">
          <p className="form-legend">
            Ô có dấu <span className="req">*</span> là bắt buộc.
          </p>
          <label className="field-label">
            <FieldLabel required>Tên đồng hồ</FieldLabel>
            <input
              className="input"
              aria-required
              aria-invalid={errors.name ? true : undefined}
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
            <FieldError>{errors.name}</FieldError>
          </label>
          <label className="field-label">
            <FieldLabel required>Chỉ số đầu</FieldLabel>
            <input
              className="input"
              aria-required
              aria-invalid={errors.initial ? true : undefined}
              inputMode="numeric"
              value={initial}
              onChange={(e) => setInitial(e.target.value.replace(/\D/g, ""))}
            />
            <FieldError>{errors.initial}</FieldError>
          </label>
          {meter.meter_type === "electric" && (
            <label className="field-label">
              Cách tính tiền điện
              <select
                className={styles.select}
                value={pricing}
                onChange={(e) => setPricing(e.target.value as Meter["pricing_mode"])}
              >
                <option value="utility_bill">Chia theo hóa đơn điện lực (khuyến nghị)</option>
                <option value="fixed">Đơn giá cố định</option>
              </select>
            </label>
          )}
          {shared && (
            <label className="field-label">
              Cách chia giữa các phòng
              <select
                className={styles.select}
                value={split}
                onChange={(e) => setSplit(e.target.value as keyof typeof SPLIT_LABELS)}
              >
                {Object.entries(SPLIT_LABELS).map(([k, label]) => (
                  <option key={k} value={k}>
                    {label}
                  </option>
                ))}
              </select>
            </label>
          )}
          <button
            type="button"
            className="btn btn-primary"
            disabled={save.pending}
            onClick={async () => {
              const found = requireFields({ name, initial }, { name: "tên đồng hồ", initial: "chỉ số đầu" });
              setErrors(found);
              if (Object.keys(found).length > 0) return focusFirstError();
              const data = {
                name: name.trim(),
                initial_reading: Number(initial),
                ...(meter.meter_type === "electric" ? { pricing_mode: pricing } : {}),
                ...(shared ? { split_method: split } : {}),
              };
              if (await save.run(() => updateMeter(meter.id, data))) await onChanged();
            }}
          >
            Lưu thay đổi
          </button>
          <button
            type="button"
            className={`btn ${styles.btnSecondary}`}
            disabled={save.pending}
            onClick={async () => {
              if (await save.run(() => updateMeter(meter.id, { active: !meter.active }))) await onChanged();
            }}
          >
            {meter.active ? "Ngưng dùng đồng hồ này" : "Dùng lại đồng hồ này"}
          </button>
          {save.error && (
            <p role="alert" className="alert-error">
              {save.error}
            </p>
          )}
          {save.done && <p className={editStyles.ok}>{save.done}</p>}

          <div className={styles.group}>
            <p className={styles.groupTitle}>Phòng dùng đồng hồ này</p>
            {usable.map((room) => {
              const on = room.id in assigned;
              return (
                <div key={room.id} className={editStyles.ratioRow}>
                  <label className={styles.check}>
                    <input type="checkbox" checked={on} onChange={(e) => toggleRoom(room.id, e.target.checked)} />
                    {room.code}
                  </label>
                  {on && shared && split === "by_ratio" && (
                    <label className="field-label">
                      <FieldLabel required>Tỉ lệ (%)</FieldLabel>
                      <input
                        className={`input ${editStyles.ratioInput}`}
                        aria-required
                        aria-invalid={errors.ratio && !assigned[room.id] ? true : undefined}
                        inputMode="decimal"
                        value={assigned[room.id]}
                        onChange={(e) => setAssigned({ ...assigned, [room.id]: e.target.value.replace(/[^\d.]/g, "") })}
                      />
                    </label>
                  )}
                </div>
              );
            })}
            <FieldError>{errors.ratio}</FieldError>
            {shared && split === "by_ratio" && (
              <p className="field-hint">Tổng tỉ lệ hiện tại: {percentSum}% (cần đủ 100%).</p>
            )}
            <button type="button" className="btn btn-primary" disabled={roomSave.pending} onClick={saveRooms}>
              Lưu danh sách phòng
            </button>
            {roomSave.error && (
              <p role="alert" className="alert-error">
                {roomSave.error}
              </p>
            )}
            {roomSave.done && <p className={editStyles.ok}>{roomSave.done}</p>}
          </div>
        </div>
      )}
    </div>
  );
}

export function MetersEditor({ rooms }: { rooms: Room[] }) {
  const [meters, setMeters] = useState<Meter[] | null>(null);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    try {
      setMeters(await listAllMeters());
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Không tải được đồng hồ");
    }
  }, []);
  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  return (
    <section className="stack">
      {error && (
        <p role="alert" className="alert-error">
          {error}
        </p>
      )}
      {meters === null && !error && <p className="text-muted">Đang tải...</p>}
      {meters?.length === 0 && <p className="text-muted">Chưa có đồng hồ nào. Thêm ở trình thiết lập nhà.</p>}
      {meters?.map((m) => (
        <MeterItem
          key={m.id}
          meter={m}
          rooms={rooms}
          onChanged={load}
        />
      ))}
    </section>
  );
}
