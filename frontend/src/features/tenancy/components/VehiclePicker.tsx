"use client";

// Chọn loại xe và biển số (tùy chọn). Dùng khi nhận người thuê và khi thêm xe sau.
import { useState } from "react";

import { formatVnd } from "@/lib/money";
import type { VehicleType } from "@/features/setup/api";

import styles from "../styles/Tenancy.module.css";

type Props = {
  types: VehicleType[];
  buttonLabel: string;
  disabled?: boolean;
  onAdd: (vehicleTypeId: number, plate: string | null) => void | Promise<void>;
};

export function VehiclePicker({ types, buttonLabel, disabled, onAdd }: Props) {
  const active = types.filter((t) => t.active);
  const [typeId, setTypeId] = useState("");
  const [plate, setPlate] = useState("");

  if (active.length === 0) return <p className="text-muted">Chưa có loại xe. Thêm ở mục Sửa phí, đồng hồ, loại xe.</p>;
  return (
    <div className={styles.vehicleForm}>
      <label className="field-label">
        Loại xe
        <select className={styles.select} value={typeId} onChange={(e) => setTypeId(e.target.value)}>
          <option value="">Chọn loại xe</option>
          {active.map((t) => (
            <option key={t.id} value={t.id}>
              {t.name} ({formatVnd(t.monthly_price)}/tháng)
            </option>
          ))}
        </select>
      </label>
      <label className="field-label">
        Biển số (không bắt buộc)
        <input className="input" value={plate} maxLength={20} onChange={(e) => setPlate(e.target.value)} />
      </label>
      <button
        type="button"
        className={`btn ${styles.secondary}`}
        disabled={disabled || !typeId}
        onClick={async () => {
          await onAdd(Number(typeId), plate.trim() || null);
          setTypeId("");
          setPlate("");
        }}
      >
        {buttonLabel}
      </button>
    </div>
  );
}
