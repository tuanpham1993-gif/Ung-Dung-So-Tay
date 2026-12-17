"use client";

// Lịch sử thu của một hóa đơn; ghi nhầm thì hủy kèm lý do (không xóa, vẫn còn trong nhật ký).
import { useCallback, useEffect, useState } from "react";

import { ApiError } from "@/lib/api";
import { formatVnd } from "@/lib/money";

import { listPayments, vnDate, voidPayment, type CollectionInvoice, type Payment } from "../api";
import { METHOD_LABELS } from "../lib/collect";
import styles from "../styles/Collect.module.css";

type Props = { invoice: CollectionInvoice; title: string; onChanged: (message: string) => Promise<void> };

export function PaymentHistory({ invoice, title, onChanged }: Props) {
  const [items, setItems] = useState<Payment[] | null>(null);
  const [voiding, setVoiding] = useState<number | null>(null);
  const [reason, setReason] = useState("");
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);

  const load = useCallback(async () => {
    try {
      setItems(await listPayments(invoice.id));
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Không tải được lịch sử thu");
    }
  }, [invoice.id]);
  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load, invoice.paid_amount]);

  async function confirmVoid(p: Payment) {
    if (!reason.trim()) {
      setError("Hãy ghi lý do hủy");
      return;
    }
    setPending(true);
    setError("");
    try {
      await voidPayment(p.id, reason.trim());
      setVoiding(null);
      setReason("");
      await onChanged(`Đã hủy lần thu ${formatVnd(Math.abs(p.amount))}`);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Không hủy được, vui lòng thử lại");
    } finally {
      setPending(false);
    }
  }

  return (
    <div className={styles.history}>
      <p className={styles.historyTitle}>
        {title}: {formatVnd(invoice.total)} · đã {invoice.total < 0 ? "trả lại" : "thu"}{" "}
        {formatVnd(Math.abs(invoice.paid_amount))}
      </p>
      {items?.length === 0 && <p className="text-muted">Chưa thu lần nào.</p>}
      <ul className={styles.historyList}>
        {items?.map((p) => (
          <li key={p.id} className={p.voided ? styles.voided : ""}>
            <span>
              {vnDate(p.paid_on)} · {METHOD_LABELS[p.method]} · <strong>{formatVnd(Math.abs(p.amount))}</strong>
              {p.received_by_name ? ` · ${p.received_by_name}` : ""}
              {p.note ? ` · ${p.note}` : ""}
            </span>
            {p.voided ? (
              <span className={styles.voidNote}>
                Đã hủy{p.voided_by_name ? ` bởi ${p.voided_by_name}` : ""}: {p.void_reason}
              </span>
            ) : voiding === p.id ? (
              <span className={styles.voidForm}>
                <input
                  className="input"
                  aria-label="Lý do hủy"
                  placeholder="Lý do hủy *"
                  value={reason}
                  maxLength={500}
                  onChange={(e) => setReason(e.target.value)}
                />
                <button type="button" className="btn" disabled={pending} onClick={() => confirmVoid(p)}>
                  Hủy lần thu
                </button>
                <button type="button" className="btn btn-ghost" onClick={() => setVoiding(null)}>
                  Thôi
                </button>
              </span>
            ) : (
              <button type="button" className="btn btn-ghost" onClick={() => setVoiding(p.id)}>
                Ghi nhầm? Hủy
              </button>
            )}
          </li>
        ))}
      </ul>
      {error && (
        <p role="alert" className="alert-error">
          {error}
        </p>
      )}
    </div>
  );
}
