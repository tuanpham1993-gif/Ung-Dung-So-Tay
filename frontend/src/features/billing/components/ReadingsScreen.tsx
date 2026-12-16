"use client";

// Nhập chỉ số cuối kỳ cho mọi đồng hồ (FR-ROOM-03, BR-01). Chỉ số cũ do máy chủ điền sẵn.
// Việc chính: mở màn → gõ chỉ số → bấm "Lưu tất cả" (3 thao tác).
import { useCallback, useEffect, useState } from "react";

import { ApiError } from "@/lib/api";

import { defaultPeriod, getPeriod, listReadings, saveReading, shiftPeriod, type Period, type ReadingRow } from "../api";
import styles from "../styles/Billing.module.css";
import { PeriodBar } from "./PeriodBar";

type Draft = { reading: string; replaced: boolean; reason: string; oldEnd: string; newStart: string };

const toDraft = (r: ReadingRow): Draft => ({
  reading: r.reading === null ? "" : String(r.reading),
  replaced: r.replacement_reason !== null,
  reason: r.replacement_reason ?? "",
  oldEnd: r.old_meter_end === null ? "" : String(r.old_meter_end),
  newStart: r.new_meter_start === null ? "" : String(r.new_meter_start),
});
const digits = (v: string) => v.replace(/\D/g, "");
const isoToday = () => {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
};

function usageOf(row: ReadingRow, d: Draft): number | null {
  if (d.reading === "") return null;
  const reading = Number(d.reading);
  if (d.replaced) {
    if (d.oldEnd === "" || d.newStart === "") return null;
    return Number(d.oldEnd) - row.previous_reading + (reading - Number(d.newStart));
  }
  return reading - row.previous_reading;
}

export function ReadingsScreen() {
  const [ym, setYm] = useState(defaultPeriod);
  const [period, setPeriod] = useState<Period | null>(null);
  const [rows, setRows] = useState<ReadingRow[] | null>(null);
  const [drafts, setDrafts] = useState<Record<number, Draft>>({});
  const [errors, setErrors] = useState<Record<number, string>>({});
  const [readOn, setReadOn] = useState(isoToday);
  const [loadError, setLoadError] = useState("");
  const [pending, setPending] = useState(false);
  const [done, setDone] = useState("");

  const load = useCallback(async () => {
    setLoadError("");
    setRows(null);
    setDone("");
    setErrors({});
    try {
      const [p, list] = await Promise.all([getPeriod(ym.year, ym.month), listReadings(ym.year, ym.month)]);
      setPeriod(p);
      setRows(list);
      setDrafts(Object.fromEntries(list.map((r) => [r.meter_id, toDraft(r)])));
    } catch (err) {
      setLoadError(err instanceof ApiError ? err.message : "Không tải được danh sách đồng hồ");
    }
  }, [ym]);
  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  const update = (id: number, patch: Partial<Draft>) =>
    setDrafts((all) => ({ ...all, [id]: { ...all[id], ...patch } }));

  async function saveAll() {
    if (!rows) return;
    setPending(true);
    setDone("");
    const nextErrors: Record<number, string> = {};
    let saved = 0;
    for (const row of rows) {
      const d = drafts[row.meter_id];
      const changed = JSON.stringify(d) !== JSON.stringify(toDraft(row));
      if (!d || d.reading === "" || !changed) continue;
      try {
        const out = await saveReading(ym.year, ym.month, row.meter_id, {
          reading: Number(d.reading),
          read_on: readOn,
          replacement_reason: d.replaced ? d.reason.trim() || null : null,
          old_meter_end: d.replaced && d.oldEnd !== "" ? Number(d.oldEnd) : null,
          new_meter_start: d.replaced && d.newStart !== "" ? Number(d.newStart) : null,
        });
        setRows((list) => list?.map((r) => (r.meter_id === out.meter_id ? out : r)) ?? null);
        saved += 1;
      } catch (err) {
        nextErrors[row.meter_id] = err instanceof ApiError ? err.message : "Không lưu được, vui lòng thử lại";
      }
    }
    setErrors(nextErrors);
    setPending(false);
    const failed = Object.keys(nextErrors).length;
    setDone(failed ? `Đã lưu ${saved} đồng hồ, ${failed} đồng hồ cần sửa` : `Đã lưu ${saved} đồng hồ`);
  }

  return (
    <div className="stack">
      <PeriodBar {...ym} period={period} onShift={(d) => setYm((p) => shiftPeriod(p, d))} />
      {loadError && (
        <p role="alert" className="alert-error">
          {loadError}
        </p>
      )}
      {!rows && !loadError && <p className="text-muted">Đang tải...</p>}
      {rows && rows.length === 0 && <p className="text-muted">Chưa có đồng hồ nào. Hãy thêm ở phần thiết lập nhà.</p>}
      {rows && rows.length > 0 && (
        <>
          <label className="field-label">
            Ngày ghi chỉ số *
            <input className="input" type="date" value={readOn} onChange={(e) => setReadOn(e.target.value)} />
          </label>
          {rows.map((row) => {
            const d = drafts[row.meter_id] ?? toDraft(row);
            const usage = usageOf(row, d);
            const lower = !d.replaced && usage !== null && usage < 0;
            return (
              <div key={row.meter_id} className={styles.card}>
                <div className={styles.head}>
                  <p className={styles.strong}>{row.meter_name}</p>
                  <span className={styles.badge}>{row.meter_type === "electric" ? "Điện" : "Nước"}</span>
                </div>
                <div className={styles.grid2}>
                  <p className={styles.nowrap}>
                    Chỉ số cũ
                    <br />
                    <span className={styles.strong}>{row.previous_reading}</span>
                  </p>
                  <label className="field-label">
                    Chỉ số mới *
                    <input
                      className="input"
                      inputMode="numeric"
                      value={d.reading}
                      aria-invalid={lower || Boolean(errors[row.meter_id])}
                      onChange={(e) => update(row.meter_id, { reading: digits(e.target.value) })}
                    />
                  </label>
                </div>
                {usage !== null && !lower && (
                  <p className={styles.ok}>
                    Dùng {usage} {row.meter_type === "electric" ? "số" : "khối"}
                  </p>
                )}
                {lower && (
                  <p className="alert-error">Chỉ số mới nhỏ hơn chỉ số cũ. Nếu đã thay đồng hồ, bấm “Thay đồng hồ”.</p>
                )}
                <label className={styles.head}>
                  <span>Thay đồng hồ trong kỳ</span>
                  <input
                    type="checkbox"
                    checked={d.replaced}
                    onChange={(e) => update(row.meter_id, { replaced: e.target.checked })}
                    style={{ width: 24, height: 24 }}
                  />
                </label>
                {d.replaced && (
                  <>
                    <label className="field-label">
                      Lý do thay *
                      <input
                        className="input"
                        value={d.reason}
                        maxLength={500}
                        onChange={(e) => update(row.meter_id, { reason: e.target.value })}
                      />
                    </label>
                    <div className={styles.grid2}>
                      <label className="field-label">
                        Số cuối đồng hồ cũ *
                        <input
                          className="input"
                          inputMode="numeric"
                          value={d.oldEnd}
                          onChange={(e) => update(row.meter_id, { oldEnd: digits(e.target.value) })}
                        />
                      </label>
                      <label className="field-label">
                        Số đầu đồng hồ mới *
                        <input
                          className="input"
                          inputMode="numeric"
                          value={d.newStart}
                          onChange={(e) => update(row.meter_id, { newStart: digits(e.target.value) })}
                        />
                      </label>
                    </div>
                  </>
                )}
                {errors[row.meter_id] && (
                  <p role="alert" className="alert-error">
                    {errors[row.meter_id]}
                  </p>
                )}
              </div>
            );
          })}
          {done && <p className={styles.ok}>{done}</p>}
          <button type="button" className="btn btn-primary" disabled={pending || !readOn} onClick={saveAll}>
            {pending ? "Đang lưu..." : "Lưu tất cả"}
          </button>
        </>
      )}
    </div>
  );
}
