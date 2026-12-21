"use client";

// Nhập chỉ số cuối kỳ cho mọi đồng hồ, gom theo phòng (FR-ROOM-03, BR-01, ảnh 05-ChiSo, chế độ "Nhập tay cả bảng").
// Chỉ số cũ do máy chủ điền sẵn. Ảnh người thuê gửi và đọc số tự động là MVP-2 (BR-37), chưa làm.
// Mỗi phòng có nút lưu riêng (không phải bấm hết mới lưu); vẫn có "Lưu tất cả" cho ai nhập cả bảng.
// Việc chính: mở màn → gõ chỉ số của phòng → "Lưu số phòng này" (3 thao tác).
import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";

import { getStructure, listMeters, type Meter, type Structure } from "@/features/setup/api";
import { listTenancies, type Tenancy } from "@/features/tenancy/api";
import { ApiError } from "@/lib/api";

import {
  defaultPeriod,
  generateInvoices,
  getPeriod,
  listReadings,
  saveReading,
  shiftPeriod,
  type Period,
  type ReadingRow,
} from "../api";
import styles from "../styles/Billing.module.css";
import { ClosingDayPanel } from "./ClosingDayPanel";
import { PeriodBar } from "./PeriodBar";
import { UtilityBillBox } from "./UtilityBillBox";

type Draft = { reading: string; replaced: boolean; reason: string; oldEnd: string; newStart: string };

const toDraft = (r: ReadingRow): Draft => ({
  reading: r.reading === null ? "" : String(r.reading),
  replaced: r.replacement_reason !== null,
  reason: r.replacement_reason ?? "",
  oldEnd: r.old_meter_end === null ? "" : String(r.old_meter_end),
  newStart: r.new_meter_start === null ? "" : String(r.new_meter_start),
});
const digits = (v: string) => v.replace(/\D/g, "");
// Hôm nay theo giờ Việt Nam (như máy chủ), không theo giờ của máy đang dùng.
const isoToday = () => new Date().toLocaleDateString("en-CA", { timeZone: "Asia/Ho_Chi_Minh" });
const fmt = (n: number) => n.toLocaleString("vi-VN");

function usageOf(row: ReadingRow, d: Draft): number | null {
  if (d.reading === "") return null;
  const reading = Number(d.reading);
  if (d.replaced) {
    if (d.oldEnd === "" || d.newStart === "") return null;
    return Number(d.oldEnd) - row.previous_reading + (reading - Number(d.newStart));
  }
  return reading - row.previous_reading;
}

type Group = { key: string; title: string; subtitle: string; rows: ReadingRow[] };

/** Gom đồng hồ theo phòng (đồng hồ riêng) và một nhóm "Dùng chung"; thứ tự phòng theo cấu trúc nhà. */
function groupRows(rows: ReadingRow[], meters: Meter[], structure: Structure | null, tenancies: Tenancy[]): Group[] {
  const roomOf = new Map<number, number>();
  for (const m of meters) if (m.kind === "private" && m.rooms.length === 1) roomOf.set(m.id, m.rooms[0].room_id);
  const groups: Group[] = [];
  for (const room of structure?.rooms ?? []) {
    const mine = rows.filter((r) => roomOf.get(r.meter_id) === room.id);
    if (mine.length === 0) continue;
    const tenant = tenancies.find((t) => t.room_id === room.id);
    groups.push({ key: `r${room.id}`, title: room.code, subtitle: tenant ? tenant.display_name : "Phòng trống", rows: mine });
  }
  const placed = new Set(groups.flatMap((g) => g.rows.map((r) => r.meter_id)));
  const rest = rows.filter((r) => !placed.has(r.meter_id));
  if (rest.length) groups.push({ key: "shared", title: "Dùng chung", subtitle: "Đồng hồ chung của nhà", rows: rest });
  return groups;
}

export function ReadingsScreen() {
  const [ym, setYm] = useState(defaultPeriod);
  const [period, setPeriod] = useState<Period | null>(null);
  const [rows, setRows] = useState<ReadingRow[] | null>(null);
  const [meters, setMeters] = useState<Meter[]>([]);
  const [structure, setStructure] = useState<Structure | null>(null);
  const [tenancies, setTenancies] = useState<Tenancy[]>([]);
  const [drafts, setDrafts] = useState<Record<number, Draft>>({});
  const [errors, setErrors] = useState<Record<number, string>>({});
  const [readOn, setReadOn] = useState(isoToday);
  const [loadError, setLoadError] = useState("");
  const [pending, setPending] = useState(false);
  const [done, setDone] = useState("");
  const [roomDone, setRoomDone] = useState<Record<string, string>>({});
  const [generated, setGenerated] = useState("");
  const latest = useRef(0);
  const busy = useRef(false);

  const load = useCallback(async () => {
    const request = ++latest.current;
    setLoadError("");
    setRows(null);
    setDone("");
    setRoomDone({});
    setGenerated("");
    setErrors({});
    try {
      const [p, list, ms, st, tn] = await Promise.all([
        getPeriod(ym.year, ym.month),
        listReadings(ym.year, ym.month),
        listMeters(),
        getStructure(),
        listTenancies(),
      ]);
      if (request !== latest.current) return; // đã đổi kỳ trong lúc tải
      setPeriod(p);
      setRows(list);
      setMeters(ms);
      setStructure(st);
      setTenancies(tn);
      setDrafts(Object.fromEntries(list.map((r) => [r.meter_id, toDraft(r)])));
    } catch (err) {
      if (request !== latest.current) return;
      setLoadError(err instanceof ApiError ? err.message : "Không tải được danh sách đồng hồ");
    }
  }, [ym]);
  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  const update = (id: number, patch: Partial<Draft>) =>
    setDrafts((all) => ({ ...all, [id]: { ...all[id], ...patch } }));

  /** Các đồng hồ đã gõ số và khác với số đã lưu. */
  const changedOf = (list: ReadingRow[]) =>
    list.filter((r) => {
      const d = drafts[r.meter_id];
      return d && d.reading !== "" && JSON.stringify(d) !== JSON.stringify(toDraft(r));
    });

  /** Lưu các đồng hồ `targets`; `scope` là "all" hoặc khóa của một phòng, để hiện kết quả đúng chỗ. */
  async function save(targets: ReadingRow[], scope: string) {
    if (busy.current || targets.length === 0) return;
    busy.current = true;
    setPending(true);
    if (scope === "all") setDone("");
    else setRoomDone((m) => ({ ...m, [scope]: "" }));
    const nextErrors: Record<number, string> = {};
    let saved = 0;
    for (const row of targets) {
      const d = drafts[row.meter_id];
      try {
        const out = await saveReading(ym.year, ym.month, row.meter_id, {
          reading: Number(d.reading),
          read_on: readOn,
          replacement_reason: d.replaced ? d.reason.trim() || null : null,
          old_meter_end: d.replaced && d.oldEnd !== "" ? Number(d.oldEnd) : null,
          new_meter_start: d.replaced && d.newStart !== "" ? Number(d.newStart) : null,
        });
        setRows((list) => list?.map((r) => (r.meter_id === out.meter_id ? out : r)) ?? null);
        setDrafts((all) => ({ ...all, [out.meter_id]: toDraft(out) }));
        saved += 1;
      } catch (err) {
        nextErrors[row.meter_id] = err instanceof ApiError ? err.message : "Không lưu được, vui lòng thử lại";
      }
    }
    // Chỉ xóa lỗi của các đồng hồ vừa lưu; lỗi của phòng khác giữ nguyên.
    setErrors((old) => {
      const kept = { ...old };
      for (const r of targets) delete kept[r.meter_id];
      return { ...kept, ...nextErrors };
    });
    busy.current = false;
    setPending(false);
    const failed = Object.keys(nextErrors).length;
    const text = failed ? `Đã lưu ${saved} đồng hồ, ${failed} đồng hồ cần sửa` : `Đã lưu ${saved} đồng hồ`;
    if (scope === "all") setDone(text);
    else setRoomDone((m) => ({ ...m, [scope]: text }));
  }

  async function generate() {
    setPending(true);
    setGenerated("");
    try {
      const res = await generateInvoices(ym.year, ym.month);
      const skipped = res.skipped.map((s) => `${s.room_code}: ${s.reason}`).join("; ");
      setGenerated(`Đã lập ${res.invoices.length} hóa đơn nháp${skipped ? `. Bỏ qua ${skipped}` : ""}`);
    } catch (err) {
      setGenerated(err instanceof ApiError ? err.message : "Không lập được hóa đơn, vui lòng thử lại");
    } finally {
      setPending(false);
    }
  }

  const groups = rows ? groupRows(rows, meters, structure, tenancies) : [];
  const complete = groups.filter((g) => g.rows.every((r) => r.reading !== null)).length;

  return (
    <div className="stack">
      <PeriodBar
        {...ym}
        period={period}
        onShift={(delta) => {
          setRows(null);
          setYm((p) => shiftPeriod(p, delta));
        }}
      />
      <ClosingDayPanel />
      {loadError && (
        <p role="alert" className="alert-error">
          {loadError}
        </p>
      )}
      {!rows && !loadError && <p className="text-muted">Đang tải...</p>}
      {rows && rows.length === 0 && <p className="text-muted">Chưa có đồng hồ nào. Hãy thêm ở phần thiết lập nhà.</p>}
      {rows && rows.length > 0 && (
        <>
          <div className={styles.summary}>
            <p className={styles.chip}>
              <span className={styles.chipNumber}>{complete}</span> nhóm đã đủ số
            </p>
            <p className={styles.chip}>
              <span className={styles.chipNumber}>{groups.length - complete}</span> nhóm chưa đủ số
            </p>
          </div>
          <p className="text-muted">
            Cách lấy chỉ số: <span className={styles.strong}>nhập tay cả bảng</span>. Người thuê tự chụp đồng hồ cho app
            đọc số sẽ có ở bản sau.
          </p>
          <label className="field-label">
            Ngày ghi chỉ số *
            <input className="input" type="date" value={readOn} onChange={(e) => setReadOn(e.target.value)} />
          </label>
          <div className={styles.readingColumns}>
            <div className={styles.roomGrid}>
              {groups.map((g) => (
                <article key={g.key} className={styles.card}>
                  <div className={styles.head}>
                    <p className={styles.strong}>
                      {g.title} <span className="text-muted">· {g.subtitle}</span>
                    </p>
                    <span className={`${styles.badge} ${g.rows.every((r) => r.reading !== null) ? "" : styles.badgeWarn}`}>
                      {g.rows.every((r) => r.reading !== null) ? "Đủ số" : "Chưa đủ số"}
                    </span>
                  </div>
                  {g.rows.map((row) => {
                    const d = drafts[row.meter_id] ?? toDraft(row);
                    const usage = usageOf(row, d);
                    const lower = !d.replaced && usage !== null && usage < 0;
                    const unit = row.meter_type === "electric" ? "số" : "khối";
                    return (
                      <div key={row.meter_id} className={styles.meterBlock}>
                        <div className={styles.head}>
                          <p className={styles.strong}>{row.meter_name}</p>
                          <p className="text-muted">Số cũ {fmt(row.previous_reading)}</p>
                        </div>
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
                        {usage !== null && !lower && (
                          <p className={styles.ok}>
                            {row.meter_type === "electric" ? "Điện" : "Nước"} {d.reading ? fmt(Number(d.reading)) : ""} (+
                            {fmt(usage)} {unit})
                          </p>
                        )}
                        {lower && (
                          <p className="alert-error">
                            Chỉ số mới nhỏ hơn chỉ số cũ. Nếu đã thay đồng hồ, bấm “Thay đồng hồ”.
                          </p>
                        )}
                        <label className={`${styles.head} ${styles.checkRow}`}>
                          <span>Thay đồng hồ trong kỳ</span>
                          <input
                            type="checkbox"
                            checked={d.replaced}
                            onChange={(e) => update(row.meter_id, { replaced: e.target.checked })}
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
                  <div className={styles.cardSave}>
                    <button
                      type="button"
                      className="btn btn-primary"
                      disabled={pending || !readOn || changedOf(g.rows).length === 0}
                      onClick={() => save(changedOf(g.rows), g.key)}
                    >
                      {g.key === "shared" ? "Lưu số dùng chung" : `Lưu số phòng ${g.title}`}
                    </button>
                    {roomDone[g.key] && <p className={styles.ok}>{roomDone[g.key]}</p>}
                  </div>
                </article>
              ))}
            </div>
            <aside className={styles.side} aria-label="Lưu và lập hóa đơn">
              {done && <p className={styles.ok}>{done}</p>}
              <button
                type="button"
                className="btn"
                disabled={pending || !readOn || changedOf(rows ?? []).length === 0}
                onClick={() => save(changedOf(rows ?? []), "all")}
              >
                {pending ? "Đang xử lý..." : "Lưu tất cả các phòng đã nhập"}
              </button>
              <UtilityBillBox year={ym.year} month={ym.month} />
              <section className={styles.card}>
                <p className={styles.strong}>Lập hóa đơn của kỳ</p>
                <p className="text-muted">
                  Lập sau khi đã nhập số và lưu. Phòng thiếu số sẽ ở trạng thái chờ số; bạn có thể gửi trước tiền phòng ở
                  trang Hóa đơn.
                </p>
                <button type="button" className="btn" disabled={pending} onClick={generate}>
                  Lập hóa đơn
                </button>
                {generated && <p className={styles.ok}>{generated}</p>}
                <Link href="/chu-nha/hoa-don" className="btn">
                  Xem hóa đơn
                </Link>
              </section>
            </aside>
          </div>
        </>
      )}
    </div>
  );
}
