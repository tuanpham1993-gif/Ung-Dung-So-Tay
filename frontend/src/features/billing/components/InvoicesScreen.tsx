"use client";

// Lập, xem trước, gửi hóa đơn của kỳ (FR-ROOM-04, BR-03, BR-04, BR-14, BR-21).
// Việc chính: mở màn → "Lập hóa đơn" → "Gửi tất cả" (3 thao tác).
import { useCallback, useEffect, useState } from "react";

import { ApiError } from "@/lib/api";
import { formatVnd } from "@/lib/money";

import {
  defaultPeriod,
  generateInvoices,
  getPeriod,
  getVariance,
  listInvoices,
  listUtilityBills,
  saveUtilityBill,
  sendAll,
  shiftPeriod,
  type Invoice,
  type Period,
  type UtilityBill,
  type Variance,
} from "../api";
import styles from "../styles/Billing.module.css";
import { InvoiceCard } from "./InvoiceCard";
import { PeriodBar } from "./PeriodBar";

const digits = (v: string) => v.replace(/\D/g, "");

export function InvoicesScreen() {
  const [ym, setYm] = useState(defaultPeriod);
  const [period, setPeriod] = useState<Period | null>(null);
  const [invoices, setInvoices] = useState<Invoice[] | null>(null);
  const [bill, setBill] = useState<UtilityBill | null>(null);
  const [variance, setVariance] = useState<Variance | null>(null);
  const [billAmount, setBillAmount] = useState("");
  const [billKwh, setBillKwh] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);

  const load = useCallback(async () => {
    setError("");
    setInvoices(null);
    try {
      const [p, list, bills, v] = await Promise.all([
        getPeriod(ym.year, ym.month),
        listInvoices(ym.year, ym.month),
        listUtilityBills(ym.year, ym.month),
        getVariance(ym.year, ym.month),
      ]);
      const house = bills.find((b) => b.meter_id === null) ?? null;
      setPeriod(p);
      setInvoices(list);
      setBill(house);
      setVariance(v);
      setBillAmount(house ? String(house.total_amount) : "");
      setBillKwh(house ? String(house.total_kwh) : "");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Không tải được hóa đơn của kỳ");
    }
  }, [ym]);
  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  async function run(action: () => Promise<string>) {
    setPending(true);
    setError("");
    setMessage("");
    try {
      setMessage(await action());
      await load();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Không thực hiện được, vui lòng thử lại");
    } finally {
      setPending(false);
    }
  }

  const drafts = invoices?.filter((i) => i.status === "draft") ?? [];
  const ready = drafts.filter((i) => i.warnings.length === 0);
  const sum = (invoices ?? []).filter((i) => i.kind !== "adjustment").reduce((s, i) => s + i.total, 0);

  return (
    <div className="stack">
      <PeriodBar {...ym} period={period} onShift={(d) => setYm((p) => shiftPeriod(p, d))} />

      <section className={styles.card} aria-label="Hóa đơn điện lực">
        <p className={styles.strong}>Hóa đơn điện lực của kỳ</p>
        <div className={styles.grid2}>
          <label className="field-label">
            Tổng tiền (đồng)
            <input
              className="input"
              inputMode="numeric"
              value={billAmount}
              onChange={(e) => setBillAmount(digits(e.target.value))}
            />
          </label>
          <label className="field-label">
            Tổng số điện
            <input
              className="input"
              inputMode="numeric"
              value={billKwh}
              onChange={(e) => setBillKwh(digits(e.target.value))}
            />
          </label>
        </div>
        {bill && <p className="text-muted">Đơn giá bình quân: {formatVnd(bill.average_unit_price)}/số</p>}
        {variance && (
          <p className="text-muted">
            Tiền điện thu từ các phòng {formatVnd(variance.collected_from_rooms)} · chênh lệch{" "}
            <span className={styles.strong}>{formatVnd(variance.variance)}</span> (điện chung, hao hụt, phòng người nhà;
            gần đúng nếu điện lực ghi số khác ngày chốt)
          </p>
        )}
        <button
          type="button"
          className={`btn ${styles.secondary}`}
          disabled={pending || !billAmount || !Number(billKwh)}
          onClick={() =>
            run(async () => {
              await saveUtilityBill(ym.year, ym.month, {
                total_amount: Number(billAmount),
                total_kwh: Number(billKwh),
              });
              return "Đã lưu hóa đơn điện lực";
            })
          }
        >
          Lưu hóa đơn điện lực
        </button>
      </section>

      <div className={styles.actions}>
        <button
          type="button"
          className="btn btn-primary"
          disabled={pending}
          onClick={() =>
            run(async () => {
              const res = await generateInvoices(ym.year, ym.month);
              const skipped = res.skipped.map((s) => `${s.room_code}: ${s.reason}`).join("; ");
              return `Đã lập ${res.invoices.length} hóa đơn nháp${skipped ? `. Bỏ qua ${skipped}` : ""}`;
            })
          }
        >
          {drafts.length ? "Lập lại hóa đơn nháp" : "Lập hóa đơn"}
        </button>
        {ready.length > 0 && (
          <button
            type="button"
            className="btn btn-primary"
            disabled={pending}
            onClick={() =>
              run(async () => {
                const res = await sendAll(ym.year, ym.month);
                const left = res.not_ready.length ? `, ${res.not_ready.length} hóa đơn còn thiếu dữ liệu` : "";
                return `Đã gửi ${res.sent.length} hóa đơn${left}`;
              })
            }
          >
            Gửi tất cả ({ready.length})
          </button>
        )}
      </div>

      {error && (
        <p role="alert" className="alert-error">
          {error}
        </p>
      )}
      {message && <p className={styles.ok}>{message}</p>}
      {!invoices && !error && <p className="text-muted">Đang tải...</p>}
      {invoices && invoices.length === 0 && (
        <p className="text-muted">Kỳ này chưa có hóa đơn. Nhập chỉ số rồi bấm “Lập hóa đơn”.</p>
      )}
      {invoices && invoices.length > 0 && (
        <>
          <p className={styles.total}>
            <span>Tổng phải thu của kỳ</span>
            <span>{formatVnd(sum)}</span>
          </p>
          {invoices.map((inv) => (
            <InvoiceCard key={inv.id} invoice={inv} onChanged={load} />
          ))}
        </>
      )}
    </div>
  );
}
