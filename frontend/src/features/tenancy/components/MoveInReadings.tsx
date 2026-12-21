"use client";

// Chỉ số điện nước lúc nhận phòng: tiền điện nước của người thuê tính từ số này.
import { useEffect, useState } from "react";

import { getMoveInMeters, saveMoveInReadings, type ReadingRow } from "@/features/billing/api";
import { ApiError } from "@/lib/api";

import { today } from "../api";
import styles from "../styles/Tenancy.module.css";
import { useSave } from "./useSave";

type Props = {
  tenancyId: number;
  startDate: string;
  failed?: { text: string; typed: Record<number, string> };
};

/** Chỉ nhắc ghi số với người mới vào: người ở lâu mà gõ số hôm nay sẽ làm thu thiếu điện nước. */
const isNewTenant = (startDate: string) => Date.parse(today()) - Date.parse(startDate) <= 31 * 86_400_000;
const saved = (row: ReadingRow) => (row.reading === null ? "" : String(row.reading));

export function MoveInReadings({ tenancyId, startDate, failed }: Props) {
  const [rows, setRows] = useState<ReadingRow[]>([]);
  const [values, setValues] = useState<Record<number, string>>({});
  const [loadError, setLoadError] = useState("");
  const save = useSave();

  const fill = (list: ReadingRow[], typed: Record<number, string> = {}) => {
    setRows(list);
    setValues(Object.fromEntries(list.map((r) => [r.meter_id, typed[r.meter_id] || saved(r)])));
  };
  useEffect(() => {
    getMoveInMeters(tenancyId)
      .then((list) => fill(list, failed?.typed))
      .catch((err) => setLoadError(err instanceof ApiError ? err.message : "Không tải được đồng hồ của phòng"));
    // Số gõ dở chỉ điền một lần khi mở khối này.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [tenancyId]);

  if (loadError) {
    return (
      <p role="alert" className="alert-error">
        {loadError}
      </p>
    );
  }
  if (rows.length === 0) return null;

  // Chỉ gửi ô đã đổi: một đồng hồ đã tính tiền không chặn việc ghi đồng hồ còn lại.
  const readings = rows
    .filter((r) => values[r.meter_id] && values[r.meter_id] !== saved(r))
    .map((r) => ({ meter_id: r.meter_id, reading: Number(values[r.meter_id]) }));
  const cleared = rows.some((r) => r.reading !== null && !values[r.meter_id]);
  const missing = rows.some((r) => r.reading === null);
  const message =
    save.error ||
    (cleared ? "Không xóa được số đã lưu, hãy gõ số đúng" : "") ||
    (missing ? failed?.text : "");

  return (
    <div className={styles.panel}>
      <p className={styles.sectionTitle}>Số đồng hồ tại ngày vào ở {startDate.split("-").reverse().join("/")}</p>
      {missing && isNewTenant(startDate) && (
        <p className="text-muted">Chưa ghi đủ số. Ghi số để tính đúng điện nước của người này.</p>
      )}
      {rows.map((r) => (
        <label key={r.meter_id} className="field-label">
          {r.meter_name} (số cũ {r.previous_reading.toLocaleString("vi-VN")})
          <input
            className="input"
            inputMode="numeric"
            value={values[r.meter_id] ?? ""}
            onChange={(e) => setValues({ ...values, [r.meter_id]: e.target.value.replace(/\D/g, "") })}
          />
        </label>
      ))}
      {message && (
        <p role="alert" className="alert-error">
          {message}
        </p>
      )}
      {save.done && <p className={styles.ok}>{save.done}</p>}
      <button
        type="button"
        className="btn btn-primary"
        disabled={save.pending || cleared || readings.length === 0}
        onClick={() => save.run(async () => fill(await saveMoveInReadings(tenancyId, readings)), "Đã lưu số lúc nhận phòng")}
      >
        {save.pending ? "Đang lưu..." : "Lưu số lúc nhận phòng"}
      </button>
    </div>
  );
}
