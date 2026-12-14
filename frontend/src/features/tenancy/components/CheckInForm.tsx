"use client";

// Nhận người thuê vào ở: tên, điện thoại, số người, ngày vào, tiền cọc, xe (FR-ROOM-02).
import { useState } from "react";

import { MoneyField } from "@/features/setup/components/MoneyField";
import type { Room, VehicleType } from "@/features/setup/api";

import { checkIn, today, type Tenancy } from "../api";
import styles from "../styles/Tenancy.module.css";
import { useSave } from "./useSave";
import { VehiclePicker } from "./VehiclePicker";

type Props = { room: Room; types: VehicleType[]; onDone: (t: Tenancy) => void | Promise<void> };

export function CheckInForm({ room, types, onDone }: Props) {
  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [people, setPeople] = useState("1");
  const [start, setStart] = useState(today());
  const [deposit, setDeposit] = useState("");
  const [vehicles, setVehicles] = useState<{ vehicle_type_id: number; plate: string | null }[]>([]);
  const save = useSave();
  const typeName = (id: number) => types.find((t) => t.id === id)?.name ?? "Xe";

  return (
    <div className={styles.panel}>
      <label className="field-label">
        Tên người thuê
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
      <div className={styles.row}>
        <label className="field-label">
          Số người ở
          <input
            className="input"
            inputMode="numeric"
            value={people}
            onChange={(e) => setPeople(e.target.value.replace(/\D/g, ""))}
          />
        </label>
        <label className="field-label">
          Ngày vào ở
          <input className="input" type="date" value={start} onChange={(e) => setStart(e.target.value)} />
        </label>
      </div>
      <MoneyField label="Tiền cọc (đồng)" value={deposit} onChange={setDeposit} hint="Để trống nếu không thu cọc" />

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
        disabled={save.pending || !name.trim() || !Number(people) || !start}
        onClick={async () => {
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
          if (ok && created) await onDone(created);
        }}
      >
        {save.pending ? "Đang lưu..." : "Nhận vào ở"}
      </button>
    </div>
  );
}
