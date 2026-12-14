"use client";

import { useCallback, useEffect, useState } from "react";

import { ApiError } from "@/lib/api";
import { formatVnd } from "@/lib/money";

import { createVehicleType, listVehicleTypes, updateVehicleType, type VehicleType } from "../api";
import editStyles from "../styles/Edit.module.css";
import styles from "../styles/Setup.module.css";
import { MoneyField } from "./MoneyField";
import { useSave } from "./useSave";

function VehicleItem({ vehicle, onChanged }: { vehicle: VehicleType; onChanged: () => Promise<void> }) {
  const [open, setOpen] = useState(false);
  const [name, setName] = useState(vehicle.name);
  const [price, setPrice] = useState(String(vehicle.monthly_price));
  const save = useSave();

  return (
    <div className={`${editStyles.item} ${vehicle.active ? "" : editStyles.itemOff}`}>
      <div className={editStyles.itemHead}>
        <div>
          <p className={editStyles.itemName}>{vehicle.name}</p>
          <p className="text-muted">
            {formatVnd(vehicle.monthly_price)}/tháng{vehicle.active ? "" : " · đang ngưng"}
          </p>
        </div>
        <button type="button" className={`btn ${styles.btnSecondary}`} onClick={() => setOpen(!open)}>
          {open ? "Đóng" : "Sửa"}
        </button>
      </div>
      {open && (
        <div className="stack">
          <label className="field-label">
            Tên loại xe
            <input className="input" value={name} onChange={(e) => setName(e.target.value)} />
          </label>
          <MoneyField label="Giá giữ xe mỗi tháng (đồng)" value={price} onChange={setPrice} />
          <p className="field-hint">Giá mới áp dụng cho hóa đơn lập sau; hóa đơn đã lập không đổi.</p>
          <button
            type="button"
            className="btn btn-primary"
            disabled={save.pending || !name.trim() || !price}
            onClick={async () => {
              if (await save.run(() => updateVehicleType(vehicle.id, { name: name.trim(), monthly_price: Number(price) })))
                await onChanged();
            }}
          >
            Lưu
          </button>
          <button
            type="button"
            className={`btn ${styles.btnSecondary}`}
            disabled={save.pending}
            onClick={async () => {
              if (await save.run(() => updateVehicleType(vehicle.id, { active: !vehicle.active }))) await onChanged();
            }}
          >
            {vehicle.active ? "Ngưng dùng loại xe này" : "Dùng lại loại xe này"}
          </button>
          {save.error && (
            <p role="alert" className="alert-error">
              {save.error}
            </p>
          )}
          {save.done && <p className={editStyles.ok}>{save.done}</p>}
        </div>
      )}
    </div>
  );
}

export function VehiclesEditor() {
  const [items, setItems] = useState<VehicleType[] | null>(null);
  const [loadError, setLoadError] = useState("");
  const [name, setName] = useState("");
  const [price, setPrice] = useState("");
  const add = useSave();

  const load = useCallback(async () => {
    try {
      setItems(await listVehicleTypes());
    } catch (err) {
      setLoadError(err instanceof ApiError ? err.message : "Không tải được loại xe");
    }
  }, []);
  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  return (
    <section className="stack">
      {loadError && (
        <p role="alert" className="alert-error">
          {loadError}
        </p>
      )}
      {items === null && !loadError && <p className="text-muted">Đang tải...</p>}
      {items?.length === 0 && <p className="text-muted">Chưa có loại xe nào.</p>}
      {items?.map((v) => <VehicleItem key={v.id} vehicle={v} onChanged={load} />)}
      <div className={styles.group}>
        <p className={styles.groupTitle}>Thêm loại xe</p>
        <label className="field-label">
          Tên loại xe
          <input className="input" value={name} onChange={(e) => setName(e.target.value)} />
        </label>
        <MoneyField label="Giá giữ xe mỗi tháng (đồng)" value={price} onChange={setPrice} />
        <button
          type="button"
          className="btn btn-primary"
          disabled={add.pending || !name.trim() || !price}
          onClick={async () => {
            if (await add.run(() => createVehicleType({ name: name.trim(), monthly_price: Number(price) }), "Đã thêm")) {
              setName("");
              setPrice("");
              await load();
            }
          }}
        >
          Thêm
        </button>
        {add.error && (
          <p role="alert" className="alert-error">
            {add.error}
          </p>
        )}
        {add.done && <p className={editStyles.ok}>{add.done}</p>}
      </div>
    </section>
  );
}
