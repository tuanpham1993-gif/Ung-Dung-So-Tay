"use client";

// Nhận người thuê vào ở: người thuê, ngày vào, tiền cọc, số đồng hồ lúc nhận, xe (FR-ROOM-02, ảnh 04-NhanVaoO).
import { useEffect, useState } from "react";

import { saveMoveInReadings } from "@/features/billing/api";
import { MoneyField } from "@/features/setup/components/MoneyField";
import { listMeters, type Meter, type Room, type VehicleType } from "@/features/setup/api";
import { ApiError } from "@/lib/api";

import { checkIn, today, type Tenancy } from "../api";
import styles from "../styles/Tenancy.module.css";
import { useSave } from "./useSave";
import { VehiclePicker } from "./VehiclePicker";

type Props = {
  room: Room;
  types: VehicleType[];
  /** `failed`: đã nhận người nhưng số đồng hồ chưa lưu được; kèm số đã gõ để khỏi gõ lại. */
  onDone: (t: Tenancy, failed?: { text: string; typed: Record<number, string> }) => void | Promise<void>;
};

export function CheckInForm({ room, types, onDone }: Props) {
  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [people, setPeople] = useState("1");
  const [start, setStart] = useState(today());
  const [deposit, setDeposit] = useState("");
  const [vehicles, setVehicles] = useState<{ vehicle_type_id: number; plate: string | null }[]>([]);
  const [meters, setMeters] = useState<Meter[]>([]);
  const [readings, setReadings] = useState<Record<number, string>>({});
  const save = useSave();
  const [submitting, setSubmitting] = useState(false);
  useEffect(() => {
    // Không tải được thì bỏ qua: số lúc nhận vẫn ghi được sau khi nhận người.
    listMeters()
      .then((all) => setMeters(all.filter((m) => m.kind === "private" && m.rooms.some((r) => r.room_id === room.id))))
      .catch(() => setMeters([]));
  }, [room.id]);
  const typeName = (id: number) => types.find((t) => t.id === id)?.name ?? "Xe";

  return (
    <div className={styles.panel}>
      <p className="text-muted">Ô có dấu * là bắt buộc.</p>
      <h3 className={styles.sectionTitle}>1. Người thuê</h3>
      <label className="field-label">
        Họ tên *
        <input className="input" value={name} maxLength={100} onChange={(e) => setName(e.target.value)} />
      </label>
      <label className="field-label">
        Số điện thoại (không bắt buộc)
        <input
          className="input"
          inputMode="tel"
          value={phone}
          maxLength={20}
          onChange={(e) => setPhone(e.target.value)}
        />
      </label>
      <label className="field-label">
        Số người ở *
        <input
          className="input"
          inputMode="numeric"
          value={people}
          onChange={(e) => setPeople(e.target.value.replace(/\D/g, ""))}
        />
      </label>

      <h3 className={styles.sectionTitle}>2. Ngày vào ở</h3>
      <label className="field-label">
        Ngày vào ở *
        <input className="input" type="date" value={start} onChange={(e) => setStart(e.target.value)} />
      </label>

      <h3 className={styles.sectionTitle}>3. Tiền cọc</h3>
      <MoneyField label="Tiền cọc (đồng)" value={deposit} onChange={setDeposit} hint="Để trống nếu không thu cọc" />

      {meters.length > 0 && (
        <>
          <h3 className={styles.sectionTitle}>4. Số đồng hồ lúc nhận phòng</h3>
          <p className="text-muted">Số đầu kỳ của người thuê: điện nước tính từ số này. Ghi sau cũng được.</p>
          {meters.map((m) => (
            <label key={m.id} className="field-label">
              {m.name}
              <input
                className="input"
                inputMode="numeric"
                value={readings[m.id] ?? ""}
                onChange={(e) => setReadings({ ...readings, [m.id]: e.target.value.replace(/\D/g, "") })}
              />
            </label>
          ))}
        </>
      )}

      <p className="field-label">Xe</p>
      {vehicles.map((v, i) => (
        <div key={i} className={styles.vehicle}>
          <span>
            {typeName(v.vehicle_type_id)}
            {v.plate ? ` · ${v.plate}` : ""}
          </span>
          <button
            type="button"
            className={`btn ${styles.secondary}`}
            aria-label={`Bỏ ${typeName(v.vehicle_type_id)}`}
            onClick={() => setVehicles(vehicles.filter((_, j) => j !== i))}
          >
            Bỏ
          </button>
        </div>
      ))}
      <VehiclePicker
        types={types}
        buttonLabel="Thêm xe"
        onAdd={(vehicle_type_id, plate) => setVehicles([...vehicles, { vehicle_type_id, plate }])}
      />

      {save.error && (
        <p role="alert" className="alert-error">
          {save.error}
        </p>
      )}
      <button
        type="button"
        className="btn btn-primary"
        disabled={submitting || !name.trim() || !Number(people) || !start}
        onClick={async () => {
          setSubmitting(true);
          let created: Tenancy | undefined;
          const ok = await save.run(async () => {
            created = await checkIn({
              room_id: room.id,
              display_name: name.trim(),
              phone: phone.trim() || null,
              people_count: Number(people),
              start_date: start,
              deposit: Number(deposit || 0),
              vehicles,
            });
          }, `Đã nhận người thuê vào phòng ${room.code}`);
          if (!ok || !created) {
            setSubmitting(false);
            return;
          }
          const given = meters
            .filter((m) => readings[m.id])
            .map((m) => ({ meter_id: m.id, reading: Number(readings[m.id]) }));
          let failed: { text: string; typed: Record<number, string> } | undefined;
          if (given.length) {
            try {
              await saveMoveInReadings(created.id, given);
            } catch (err) {
              const reason = err instanceof ApiError ? err.message : "vui lòng thử lại";
              failed = { text: `Đã nhận người, nhưng chưa lưu được số đồng hồ: ${reason}`, typed: readings };
            }
          }
          await onDone(created, failed);
        }}
      >
        {submitting ? "Đang lưu..." : "Lưu và nhận người"}
      </button>
    </div>
  );
}
