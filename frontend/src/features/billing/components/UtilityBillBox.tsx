"use client";

// Hóa đơn điện lực của nhà trong kỳ (FR-ROOM-11, BR-14, BR-21): tổng tiền, tổng số điện, chênh lệch.
import { useCallback, useEffect, useRef, useState } from "react";

import { ApiError } from "@/lib/api";
import { formatVnd } from "@/lib/money";

import { getVariance, listUtilityBills, saveUtilityBill, type UtilityBill, type Variance } from "../api";
import styles from "../styles/Billing.module.css";

const digits = (v: string) => v.replace(/\D/g, "");

export function UtilityBillBox({ year, month }: { year: number; month: number }) {
  const [bill, setBill] = useState<UtilityBill | null>(null);
  const [variance, setVariance] = useState<Variance | null>(null);
  const [amount, setAmount] = useState("");
  const [kwh, setKwh] = useState("");
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const latest = useRef(0);

  const load = useCallback(async () => {
    const request = ++latest.current;
    setBill(null);
    setVariance(null);
    setAmount("");
    setKwh("");
    setError("");
    setMessage("");
    try {
      const [bills, v] = await Promise.all([listUtilityBills(year, month), getVariance(year, month)]);
      if (request !== latest.current) return; // đã đổi kỳ trong lúc tải
      const house = bills.find((b) => b.meter_id === null) ?? null;
      setBill(house);
      setVariance(v);
      setAmount(house ? String(house.total_amount) : "");
      setKwh(house ? String(house.total_kwh) : "");
    } catch (err) {
      if (request !== latest.current) return;
      setError(err instanceof ApiError ? err.message : "Không tải được hóa đơn điện lực");
    }
  }, [year, month]);
  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  async function save() {
    setPending(true);
    setError("");
    setMessage("");
    try {
      await saveUtilityBill(year, month, { total_amount: Number(amount), total_kwh: Number(kwh) });
      setMessage("Đã lưu hóa đơn điện lực");
      await load();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Không lưu được, vui lòng thử lại");
    } finally {
      setPending(false);
    }
  }

  return (
    <section className={styles.card} aria-label="Hóa đơn điện lực">
      <p className={styles.strong}>Hóa đơn điện lực của nhà (tháng {month}/{year})</p>
      <div className={styles.grid2}>
        <label className="field-label">
          Số tiền (đồng) *
          <input className="input" inputMode="numeric" value={amount} onChange={(e) => setAmount(digits(e.target.value))} />
        </label>
        <label className="field-label">
          Tổng số kWh *
          <input className="input" inputMode="numeric" value={kwh} onChange={(e) => setKwh(digits(e.target.value))} />
        </label>
      </div>
      {bill && <p className="text-muted">Đơn giá bình quân: {formatVnd(bill.average_unit_price)}/số</p>}
      {variance && (
        <p className="text-muted">
          Tiền điện thu từ các phòng {formatVnd(variance.collected_from_rooms)} · chênh lệch{" "}
          <span className={styles.strong}>{formatVnd(variance.variance)}</span> (điện chung, hao hụt, phòng người nhà; gần
          đúng nếu điện lực ghi số khác ngày chốt)
        </p>
      )}
      {error && (
        <p role="alert" className="alert-error">
          {error}
        </p>
      )}
      {message && <p className={styles.ok}>{message}</p>}
      <button type="button" className="btn" disabled={pending || !amount || !Number(kwh)} onClick={save}>
        Lưu hóa đơn điện lực
      </button>
    </section>
  );
}
