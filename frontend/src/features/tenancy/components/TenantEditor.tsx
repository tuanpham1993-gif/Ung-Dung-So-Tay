"use client";

// Sửa thông tin người thuê đang ở và xe của họ (FR-ROOM-02).
import { useState } from "react";

import { formatVnd } from "@/lib/money";
import { MoneyField } from "@/features/setup/components/MoneyField";
import type { VehicleType } from "@/features/setup/api";

import { addVehicle, removeVehicle, updateTenancy, type Tenancy } from "../api";
import styles from "../styles/Tenancy.module.css";
import { useSave } from "./useSave";
import { VehiclePicker } from "./VehiclePicker";

type Props = { tenancy: Tenancy; types: VehicleType[]; onChanged: (t: Tenancy) => void };

export function TenantEditor({ tenancy, types, onChanged }: Props) {
  const [name, setName] = useState(tenancy.display_name);
  const [phone, setPhone] = useState(tenancy.phone ?? "");
  const [people, setPeople] = useState(String(tenancy.people_count));
  const [deposit, setDeposit] = useState(String(tenancy.deposit));
  const info = useSave();
  const vehicles = useSave();
  const typeName = (id: number) => types.find((t) => t.id === id)?.name ?? "Xe";

  return (
    <div className={styles.panel}>
      <p className="text-muted">
        Vào ở từ {tenancy.start_date.split("-").reverse().join("/")} · cọc {formatVnd(tenancy.deposit)}
      </p>
      <label className="field-label">
        Tên người thuê
        <input className="input" value={name} maxLength={100} onChange={(e) => setName(e.target.value)} />
      </label>
      <label className="field-label">
        Số điện thoại
        <input
          className="input"
          inputMode="tel"
          value={phone}
          maxLength={20}
          onChange={(e) => setPhone(e.target.value)}
        />
      </label>
      <label className="field-label">
        Số người ở
        <input
          className="input"
          inputMode="numeric"
          value={people}
          onChange={(e) => setPeople(e.target.value.replace(/\D/g, ""))}
        />
      </label>
      <MoneyField label="Tiền cọc (đồng)" value={deposit} onChange={setDeposit} />
      {info.error && (
        <p role="alert" className="alert-error">
          {info.error}
        </p>
      )}
      {info.done && <p className={styles.ok}>{info.done}</p>}
      <button
        type="button"
        className="btn btn-primary"
        disabled={info.pending || !name.trim() || !Number(people)}
        onClick={async () => {
          await info.run(async () =>
            onChanged(
              await updateTenancy(tenancy.id, {
                display_name: name.trim(),
                phone: phone.trim() || null,
                people_count: Number(people),
                deposit: Number(deposit || 0),
              }),
            ),
          );
        }}
      >
        Lưu thông tin
      </button>

      <p className="field-label">Xe đang giữ</p>
      {tenancy.vehicles.length === 0 && <p className="text-muted">Chưa có xe.</p>}
      {tenancy.vehicles.map((v) => (
        <div key={v.id} className={styles.vehicle}>
          <span>
            {typeName(v.vehicle_type_id)}
            {v.plate ? ` · ${v.plate}` : ""}
          </span>
          <button
            type="button"
            className={`btn ${styles.secondary}`}
            disabled={vehicles.pending}
            aria-label={`Gỡ ${typeName(v.vehicle_type_id)}`}
            onClick={() => vehicles.run(async () => onChanged(await removeVehicle(tenancy.id, v.id)), "Đã gỡ xe")}
          >
            Gỡ
          </button>
        </div>
      ))}
      <VehiclePicker
        types={types}
        buttonLabel="Thêm xe"
        disabled={vehicles.pending}
        onAdd={async (vehicle_type_id, plate) => {
          await vehicles.run(async () => onChanged(await addVehicle(tenancy.id, { vehicle_type_id, plate })), "Đã thêm xe");
        }}
      />
      {vehicles.error && (
        <p role="alert" className="alert-error">
          {vehicles.error}
        </p>
      )}
      {vehicles.done && <p className={styles.ok}>{vehicles.done}</p>}
    </div>
  );
}
