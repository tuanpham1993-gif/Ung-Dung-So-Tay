"use client";

// Một hóa đơn: các dòng phí, cảnh báo thiếu dữ liệu, gửi, lập bản điều chỉnh (BR-03).
import { useState } from "react";

import { ApiError } from "@/lib/api";
import { formatVnd } from "@/lib/money";

import { addAdjustment, KIND_LABELS, sendInvoice, STATUS_LABELS, vnDate, type Invoice, type InvoiceLine } from "../api";
import styles from "../styles/Billing.module.css";

function detail(line: InvoiceLine): string {
  const meta = line.meta ?? {};
  if (typeof meta.usage === "number") {
    return `${meta.previous ?? "?"} → ${meta.reading ?? "?"}: ${line.quantity} × ${formatVnd(line.unit_price)}`;
  }
  if (line.days !== null && line.period_days !== null) {
    return `${formatVnd(line.quantity * line.unit_price)} × ${line.days}/${line.period_days} ngày`;
  }
  if (line.quantity > 1) return `${line.quantity} × ${formatVnd(line.unit_price)}`;
  return "";
}

export function InvoiceCard({ invoice, onChanged }: { invoice: Invoice; onChanged: () => Promise<void> }) {
  const [open, setOpen] = useState(false);
  const [adjusting, setAdjusting] = useState(false);
  const [label, setLabel] = useState("");
  const [amount, setAmount] = useState("");
  const [note, setNote] = useState("");
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");

  async function run(action: () => Promise<unknown>) {
    setPending(true);
    setError("");
    try {
      await action();
      await onChanged();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Không thực hiện được, vui lòng thử lại");
    } finally {
      setPending(false);
    }
  }

  const warn = invoice.warnings.length > 0 || invoice.display_status === "overdue";
  const amountNumber = Number(amount.replace(/[^\d-]/g, ""));

  return (
    <article className={styles.card}>
      <div className={styles.head}>
        <div>
          <p className={styles.strong}>
            Phòng {invoice.room_code} · {invoice.tenant_name}
          </p>
          <p className="text-muted">
            {KIND_LABELS[invoice.kind]}
            {invoice.due_date ? ` · hạn ${vnDate(invoice.due_date)}` : ""}
          </p>
        </div>
        <span className={`${styles.badge} ${warn ? styles.badgeWarn : ""}`}>
          {STATUS_LABELS[invoice.display_status]}
        </span>
      </div>
      <p className={styles.total}>
        <span>Tổng</span>
        <span>{formatVnd(invoice.total)}</span>
      </p>
      {invoice.warnings.map((w) => (
        <p key={w} className="alert-error">
          {w}
        </p>
      ))}
      {invoice.note && <p className="text-muted">Lý do: {invoice.note}</p>}
      <div className={styles.actions}>
        <button type="button" className={`btn ${styles.secondary}`} aria-expanded={open} onClick={() => setOpen(!open)}>
          {open ? "Ẩn chi tiết" : "Xem chi tiết"}
        </button>
        {invoice.status === "draft" && invoice.warnings.length === 0 && (
          <button
            type="button"
            className="btn btn-primary"
            disabled={pending}
            onClick={() => run(() => sendInvoice(invoice.id))}
          >
            Gửi
          </button>
        )}
        {invoice.status !== "draft" && invoice.kind !== "adjustment" && (
          <button type="button" className={`btn ${styles.secondary}`} onClick={() => setAdjusting(!adjusting)}>
            Điều chỉnh
          </button>
        )}
      </div>
      {open && (
        <div>
          {invoice.lines.map((line) => (
            <div key={line.id} className={styles.line}>
              <span>
                {line.label}
                <br />
                <span className={styles.lineDetail}>{detail(line)}</span>
              </span>
              <span>{formatVnd(line.amount)}</span>
            </div>
          ))}
          {invoice.rounding_adjustment !== 0 && (
            <div className={styles.line}>
              <span>Làm tròn</span>
              <span>{formatVnd(invoice.rounding_adjustment)}</span>
            </div>
          )}
        </div>
      )}
      {adjusting && (
        <div className="stack">
          <label className="field-label">
            Nội dung điều chỉnh *
            <input className="input" value={label} maxLength={200} onChange={(e) => setLabel(e.target.value)} />
          </label>
          <label className="field-label">
            Số tiền (đồng; ghi dấu trừ nếu giảm) *
            <input className="input" inputMode="numeric" value={amount} onChange={(e) => setAmount(e.target.value)} />
          </label>
          <label className="field-label">
            Lý do *
            <textarea
              className="input"
              rows={2}
              value={note}
              maxLength={1000}
              onChange={(e) => setNote(e.target.value)}
            />
          </label>
          <button
            type="button"
            className="btn btn-primary"
            disabled={pending || !label.trim() || !note.trim() || !amountNumber}
            onClick={() =>
              run(async () => {
                await addAdjustment(invoice.id, { label: label.trim(), amount: amountNumber, note: note.trim() });
                setAdjusting(false);
              })
            }
          >
            Lập bản điều chỉnh
          </button>
        </div>
      )}
      {error && (
        <p role="alert" className="alert-error">
          {error}
        </p>
      )}
    </article>
  );
}
