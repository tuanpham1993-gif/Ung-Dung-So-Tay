"use client";

// Trang chủ Sổ tay cho thuê (ảnh 01-Main): số liệu của kỳ, việc của kỳ, điều cần để ý, phòng chưa đóng tiền.
// Mọi số lấy từ API đã có; phần nào không tải được thì ghi rõ, không hiện số giả.
import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";

import {
  defaultPeriod,
  getCollection,
  getPeriod,
  listReadings,
  listUtilityBills,
  shiftPeriod,
  type Collection,
  type Period,
} from "@/features/billing/api";
import { PeriodBar } from "@/features/billing/components/PeriodBar";
import { TENANT_STATUS } from "@/features/billing/lib/collect";
import { listTenancies } from "@/features/tenancy/api";
import { ApiError } from "@/lib/api";
import { getMe } from "@/lib/auth";
import { formatVnd } from "@/lib/money";

import { notices, periodSteps, summarize } from "../lib/rental-home";
import styles from "../styles/RentalHome.module.css";

type Extra = {
  readings: { total: number; filled: number } | null;
  hasUtilityBill: boolean | null;
  leaving: { room: string; date: string }[];
};

export function RentalHome() {
  const [ym, setYm] = useState(defaultPeriod);
  const [period, setPeriod] = useState<Period | null>(null);
  const [data, setData] = useState<Collection | null>(null);
  const [extra, setExtra] = useState<Extra>({ readings: null, hasUtilityBill: null, leaving: [] });
  const [name, setName] = useState("");
  const [error, setError] = useState("");
  const latest = useRef(0);

  useEffect(() => {
    getMe()
      .then((me) => setName(me.display_name))
      .catch(() => setName(""));
  }, []);

  const load = useCallback(async () => {
    const request = ++latest.current;
    setError("");
    let c: Collection;
    try {
      const [p, collection] = await Promise.all([getPeriod(ym.year, ym.month), getCollection(ym.year, ym.month)]);
      c = collection;
      if (request !== latest.current) return; // đã đổi kỳ trong lúc tải
      setPeriod(p);
      setData(c);
    } catch (err) {
      if (request !== latest.current) return;
      setData(null);
      setError(err instanceof ApiError ? err.message : "Không tải được số liệu của kỳ");
      return;
    }
    // Các phần phụ tải riêng: một phần lỗi thì ghi "chưa đọc được", không làm trắng cả trang.
    const [readings, bills, tenancies] = await Promise.allSettled([
      listReadings(ym.year, ym.month),
      listUtilityBills(ym.year, ym.month),
      listTenancies(),
    ]);
    if (request !== latest.current) return;
    const codeOf = new Map(c.groups.flatMap((g) => g.rooms.map((r) => [r.room_id, r.room_code] as const)));
    setExtra({
      readings:
        readings.status === "fulfilled"
          ? { total: readings.value.length, filled: readings.value.filter((r) => r.reading !== null).length }
          : null,
      hasUtilityBill: bills.status === "fulfilled" ? bills.value.some((b) => b.meter_id === null) : null,
      leaving:
        tenancies.status === "fulfilled"
          ? tenancies.value
              .filter((t) => t.notice_date && !t.end_date)
              .map((t) => ({
                room: String(codeOf.get(t.room_id) ?? "Phòng"),
                date: t.notice_date!.split("-").reverse().slice(0, 2).join("/"),
              }))
          : [],
    });
  }, [ym]);
  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  const s = data ? summarize(data) : null;
  const steps = s ? periodSteps({ ...extra, invoices: s.invoices, rooms: s.rooms }) : [];
  const nextIndex = steps.findIndex((step) => !step.done);
  const alerts = s ? notices(s, extra.hasUtilityBill, extra.leaving) : [];

  return (
    <div className="stack">
      <div className={styles.head}>
        <div>
          <p className="eyebrow">Sổ tay cho thuê</p>
          <h1 className="page-title">{name ? `Chào ${name}, hôm nay làm gì?` : "Hôm nay làm gì?"}</h1>
          {data && s && (
            <p className="text-muted">
              {s.rentalRooms} phòng cho thuê · {s.occupied} đang có người
            </p>
          )}
        </div>
        <div className={styles.period}>
          <PeriodBar
            year={ym.year}
            month={ym.month}
            period={period}
            onShift={(delta) => {
              setData(null);
              setYm((p) => shiftPeriod(p, delta));
            }}
          />
        </div>
      </div>

      {error && (
        <p role="alert" className="alert-error">
          {error}{" "}
          <button type="button" className="btn" onClick={() => void load()}>
            Thử lại
          </button>
        </p>
      )}
      {!data && !error && <p className="text-muted">Đang tải...</p>}

      {data && s && (
        <>
          <div className={styles.cards} aria-label="Số liệu của kỳ">
            <Card label="Phải thu kỳ này" value={formatVnd(data.billed)} note={`${s.invoices.total} hóa đơn`} />
            <Card
              label="Đã thu"
              value={formatVnd(data.paid)}
              tone="ok"
              note={s.paidRooms.length ? `${s.paidRooms.slice(0, 4).join(", ")} đã đủ` : "Chưa phòng nào đủ"}
            />
            <Card
              label={data.owed < 0 ? "Còn phải trả lại" : "Còn phải thu"}
              value={formatVnd(Math.abs(data.owed))}
              tone="bad"
              note={`${s.debtors.length} phòng chưa đóng đủ`}
            />
            <Card
              label="Phòng trống"
              value={String(s.empty.length)}
              note={`${s.empty.slice(0, 4).join(", ") || "Không có"} · ${s.occupied}/${s.rentalRooms} phòng có người`}
            />
          </div>

          <div className={styles.columns}>
            <section className={styles.panel} aria-label="Việc của kỳ">
              <h2 className={styles.panelTitle}>
                Việc của kỳ {ym.month}/{ym.year}
              </h2>
              <p className="text-muted">Làm lần lượt từ trên xuống. Bước nào xong app tự đánh dấu.</p>
              <ol className={styles.steps}>
                {steps.map((step, i) => (
                  <li key={step.key} className={styles.step}>
                    <span className={`${styles.mark} ${step.done ? styles.markDone : ""}`} aria-hidden="true">
                      {step.done ? "✓" : i + 1}
                    </span>
                    <span className={styles.stepText}>
                      <span className={styles.stepTitle}>
                        {step.title}
                        {i === nextIndex && <span className={styles.next}> Việc tiếp theo</span>}
                      </span>
                      <span className="text-muted">{step.detail}</span>
                    </span>
                    <Link href={step.action.href} className={`btn ${i === nextIndex ? "btn-primary" : ""}`}>
                      {step.action.label}
                    </Link>
                  </li>
                ))}
              </ol>
            </section>

            <aside className={styles.panel} aria-label="Cần để ý">
              <h2 className={styles.panelTitle}>Cần để ý</h2>
              {alerts.length === 0 && <p className="text-muted">Không có gì cần lưu ý.</p>}
              <ul className={styles.notices}>
                {alerts.map((n) => (
                  <li key={n.title}>
                    <p className={styles.stepTitle}>{n.title}</p>
                    <p className="text-muted">{n.text}</p>
                  </li>
                ))}
              </ul>
            </aside>
          </div>

          <section aria-label="Phòng chưa đóng tiền" className="stack">
            <div className={styles.head}>
              <h2 className={styles.panelTitle}>Phòng chưa đóng tiền</h2>
              <Link href="/chu-nha/hoa-don" className="link">
                Xem tất cả hóa đơn
              </Link>
            </div>
            {s.debtors.length === 0 ? (
              <p className="text-muted">Không phòng nào còn nợ.</p>
            ) : (
              <div className={styles.tableWrap}>
                <table className={styles.table}>
                  <thead>
                    <tr>
                      <th scope="col">Phòng</th>
                      <th scope="col">Người thuê</th>
                      <th scope="col" className={styles.money}>
                        Số tiền
                      </th>
                      <th scope="col">Trạng thái</th>
                    </tr>
                  </thead>
                  <tbody>
                    {s.debtors.map(({ room, tenant }) => (
                      <tr key={tenant.tenancy_id}>
                        <th scope="row">{room}</th>
                        <td>{tenant.tenant_name}</td>
                        <td className={styles.money}>{formatVnd(tenant.owed)}</td>
                        <td>
                          <span className={`${styles.pill} ${styles[TENANT_STATUS[tenant.status].tone]}`}>
                            {TENANT_STATUS[tenant.status].label}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </>
      )}
    </div>
  );
}

function Card({ label, value, note, tone }: { label: string; value: string; note: string; tone?: "ok" | "bad" }) {
  return (
    <div className={styles.card}>
      <span className="text-muted">{label}</span>
      <span className={`${styles.cardValue} ${tone ? styles[tone] : ""}`}>{value}</span>
      <span className="text-muted">{note}</span>
    </div>
  );
}
