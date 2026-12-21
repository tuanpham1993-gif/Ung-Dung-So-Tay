"use client";

// Thu tiền tháng (F08 FR-ROOM-06) và bảng thu của kỳ theo lầu (F07 FR-ROOM-01).
// Việc chính: mở màn → "Đã thu" ở dòng người thuê → "Xác nhận" (3 thao tác).
import { useCallback, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";

import { ApiError } from "@/lib/api";
import { formatVnd } from "@/lib/money";

import {
  defaultPeriod,
  getCollection,
  getPeriod,
  KIND_LABELS,
  shiftPeriod,
  type Collection,
  type CollectionTenant,
  type Period,
} from "../api";
import { openInvoices, TENANT_STATUS } from "../lib/collect";
import styles from "../styles/Collect.module.css";
import { PaymentHistory } from "./PaymentHistory";
import { PaySheet } from "./PaySheet";
import { PeriodBar } from "./PeriodBar";

const ROOM_TYPE_NOTE = { family: "Phòng người nhà · không thu", vacant: "Phòng trống", inactive: "Ngưng dùng" };

export function CollectScreen() {
  const params = useSearchParams();
  const [ym, setYm] = useState(() => {
    const year = Number(params.get("y"));
    const month = Number(params.get("m"));
    return year >= 2000 && month >= 1 && month <= 12 ? { year, month } : defaultPeriod();
  });
  const [period, setPeriod] = useState<Period | null>(null);
  const [data, setData] = useState<Collection | null>(null);
  const [error, setError] = useState("");
  const [paying, setPaying] = useState<number | null>(null); // tenancy_id đang mở khung Đã thu
  const [history, setHistory] = useState<number | null>(null); // tenancy_id đang xem lịch sử
  const [message, setMessage] = useState("");

  const load = useCallback(async () => {
    setError("");
    try {
      const [p, c] = await Promise.all([getPeriod(ym.year, ym.month), getCollection(ym.year, ym.month)]);
      setPeriod(p);
      setData(c);
    } catch (err) {
      setData(null);
      setError(err instanceof ApiError ? err.message : "Không tải được bảng thu của kỳ");
    }
  }, [ym]);
  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  function shift(delta: number) {
    setPaying(null);
    setHistory(null);
    setMessage("");
    setData(null);
    setYm((p) => shiftPeriod(p, delta));
  }

  async function done(text: string) {
    setPaying(null);
    setMessage(text);
    await load();
  }

  return (
    <div className="stack">
      <PeriodBar year={ym.year} month={ym.month} period={period} onShift={shift} />
      {error && (
        <p role="alert" className="alert-error">
          {error}
        </p>
      )}
      {data && (
        <div className={styles.totals} aria-label="Tổng của kỳ">
          <Figure label="Phải thu" value={data.billed} />
          <Figure label="Đã thu" value={data.paid} tone="ok" />
          <Figure label={data.owed < 0 ? "Còn trả lại" : "Còn nợ"} value={Math.abs(data.owed)} tone="bad" />
        </div>
      )}
      {message && (
        <p role="status" className={styles.message}>
          {message}
        </p>
      )}
      {!data && !error && <p className="text-muted">Đang tải…</p>}
      {data && data.groups.length === 0 && <p className="text-muted">Nhà chưa có phòng.</p>}
      {data && data.groups.length > 0 && (
        <div className={styles.columns}>
          <div className={styles.main}>
            {data.groups.map((g) => (
              <section key={g.name} className="stack" aria-label={g.name}>
                <h2 className={styles.group}>{g.name}</h2>
                <ul className={styles.list}>
                  {g.rooms.map((room) =>
                    room.tenants.length === 0 ? (
                      <li key={room.room_id} className={`${styles.row} ${styles.rowMuted}`}>
                        <span className={styles.who}>
                          <span className={styles.name}>{room.room_code}</span>
                          <span className={styles.room}>
                            {room.room_type === "rental" ? "Chưa có người ở" : ROOM_TYPE_NOTE[room.room_type]}
                          </span>
                        </span>
                      </li>
                    ) : (
                      room.tenants.map((t) => (
                        <TenantRow
                          key={t.tenancy_id}
                          roomCode={room.room_code}
                          tenant={t}
                          paying={paying === t.tenancy_id}
                          showHistory={history === t.tenancy_id}
                          onPay={() => {
                            setMessage("");
                            setPaying(paying === t.tenancy_id ? null : t.tenancy_id);
                          }}
                          onHistory={() => setHistory(history === t.tenancy_id ? null : t.tenancy_id)}
                          onDone={done}
                        />
                      ))
                    ),
                  )}
                </ul>
              </section>
            ))}
          </div>
          <Debtors data={data} />
        </div>
      )}
    </div>
  );
}

/** Khung "Còn nợ theo phòng" bên phải (ảnh 08-ThuTien): ai còn nợ bao nhiêu, nợ nhiều nhất lên trên. */
function Debtors({ data }: { data: Collection }) {
  const debtors = data.groups
    .flatMap((g) => g.rooms.flatMap((r) => r.tenants.map((t) => ({ room: r.room_code, tenant: t }))))
    .filter(({ tenant }) => tenant.owed > 0)
    .sort((a, b) => b.tenant.owed - a.tenant.owed);
  return (
    <aside className={styles.aside} aria-label="Còn nợ theo phòng">
      <h2 className={styles.asideTitle}>Còn nợ theo phòng</h2>
      {debtors.length === 0 && <p className="text-muted">Không phòng nào còn nợ.</p>}
      <ul className={styles.debtList}>
        {debtors.map(({ room, tenant }) => (
          <li key={tenant.tenancy_id} className={styles.debtRow}>
            <span className={styles.who}>
              <span className={styles.name}>
                {room} · {tenant.tenant_name}
              </span>
              <span className={styles.room}>{TENANT_STATUS[tenant.status].label}</span>
            </span>
            <span className={styles.owed}>{formatVnd(tenant.owed)}</span>
          </li>
        ))}
      </ul>
      {debtors.length > 0 && (
        <p className={styles.debtTotal}>
          <span>Tổng còn nợ</span>
          <span>{formatVnd(debtors.reduce((s, d) => s + d.tenant.owed, 0))}</span>
        </p>
      )}
    </aside>
  );
}

function Figure({ label, value, tone }: { label: string; value: number; tone?: "ok" | "bad" }) {
  return (
    <div className={styles.figure}>
      <span className={styles.figureLabel}>{label}</span>
      <span className={`${styles.figureValue} ${tone ? styles[tone] : ""}`}>{formatVnd(value)}</span>
    </div>
  );
}

type RowProps = {
  roomCode: string;
  tenant: CollectionTenant;
  paying: boolean;
  showHistory: boolean;
  onPay: () => void;
  onHistory: () => void;
  onDone: (message: string) => Promise<void>;
};

function TenantRow({ roomCode, tenant: t, paying, showHistory, onPay, onHistory, onDone }: RowProps) {
  const status = TENANT_STATUS[t.status];
  const open = openInvoices(t.invoices);
  const refund = t.owed < 0;
  const sent = t.invoices.filter((i) => i.status !== "draft");
  return (
    <li className={styles.row}>
      <div className={styles.rowHead}>
        <span className={styles.who}>
          <span className={styles.name}>{t.tenant_name}</span>
          <span className={styles.room}>
            {roomCode}
            {t.moved_out ? " · đã trả phòng" : ""}
          </span>
        </span>
        <span className={styles.side}>
          <span className={`${styles.chip} ${styles[status.tone]}`}>{status.label}</span>
          {t.owed !== 0 && <span className={styles.owed}>{formatVnd(Math.abs(t.owed))}</span>}
        </span>
      </div>
      <div className={styles.rowActions}>
        {open.length > 0 && (
          <button type="button" className={`btn ${paying ? "" : "btn-primary"}`} onClick={onPay}>
            {paying ? "Đóng" : refund ? "Đã trả lại" : "Đã thu"}
          </button>
        )}
        {sent.length > 0 && (
          <button type="button" className="btn btn-ghost" onClick={onHistory} aria-expanded={showHistory}>
            {showHistory ? "Ẩn lịch sử" : "Lịch sử thu"}
          </button>
        )}
      </div>
      {paying && <PaySheet tenantName={t.tenant_name} invoices={open} onDone={onDone} />}
      {showHistory && (
        <div className="stack">
          {sent.map((i) => (
            <PaymentHistory key={i.id} invoice={i} title={KIND_LABELS[i.kind]} onChanged={onDone} />
          ))}
        </div>
      )}
    </li>
  );
}
