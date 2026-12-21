"use client";

// Khung chi tiết một hóa đơn: các dòng phí, gửi, gửi trước tiền phòng, hủy nháp, điều chỉnh (BR-03, BR-04).
import Link from "next/link";
import { useState } from "react";

import { ApiError } from "@/lib/api";
import { formatVnd } from "@/lib/money";

import {
  addAdjustment,
  cancelInvoice,
  KIND_LABELS,
  sendInvoice,
  sendRentOnly,
  STATUS_LABELS,
  vnDate,
  type Invoice,
  type InvoiceLine,
} from "../api";
import styles from "../styles/Billing.module.css";
import { PaymentInfoBox } from "./PaymentInfoBox";

const number = (value: unknown) => (typeof value === "number" ? value.toLocaleString("vi-VN") : "?");

function detail(line: InvoiceLine): string {
  const meta = line.meta ?? {};
  if (typeof meta.usage === "number") {
    const unit = meta.meter_type === "water" ? "khối" : "số";
    return `${number(meta.previous)} → ${number(meta.reading)} · ${number(line.quantity)} ${unit} × ${formatVnd(line.unit_price)}`;
  }
  if (line.days !== null && line.period_days !== null) {
    return `${formatVnd(line.quantity * line.unit_price)} × ${line.days}/${line.period_days} ngày`;
  }
  if (line.quantity > 1) return `${line.quantity} × ${formatVnd(line.unit_price)}`;
  return "";
}

export function StatusPill({ status }: { status: Invoice["display_status"] }) {
  return <span className={`${styles.pill} ${styles[status]}`}>{STATUS_LABELS[status]}</span>;
}

type Props = {
  invoice: Invoice;
  /** Kỳ đang xem: mang sang màn thu tiền để không ghi nhầm tháng. */
  period: { year: number; month: number };
  onChanged: () => Promise<void>;
};

export function InvoiceDetail({ invoice, period, onChanged }: Props) {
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

  const isDraft = invoice.status === "draft";
  const missing = invoice.warnings.length > 0;
  const amountNumber = Number(amount.replace(/[^\d-]/g, ""));

  return (
    <div className={styles.card}>
      <div className={styles.head}>
        <h2 className={styles.strong}>
          {invoice.room_code} · {invoice.tenant_name}
        </h2>
        <StatusPill status={invoice.display_status} />
      </div>
      <p className="text-muted">
        {KIND_LABELS[invoice.kind]}
        {invoice.due_date ? ` · hạn đóng ${vnDate(invoice.due_date)}` : ""}
      </p>
      <div>
        {invoice.lines.map((line) => (
          <div key={line.id} className={styles.line}>
            <span>
              {line.label}
              <br />
              <span className={styles.lineDetail}>{detail(line)}</span>
            </span>
            <span className={styles.nowrap}>{formatVnd(line.amount)}</span>
          </div>
        ))}
        {invoice.rounding_adjustment !== 0 && (
          <div className={styles.line}>
            <span>Làm tròn</span>
            <span>{formatVnd(invoice.rounding_adjustment)}</span>
          </div>
        )}
      </div>
      <p className={styles.total}>
        <span>Tổng cộng</span>
        <span>{formatVnd(invoice.total)}</span>
      </p>
      {invoice.paid_amount > 0 && <p className="text-muted">Đã thu {formatVnd(invoice.paid_amount)}</p>}
      {invoice.warnings.map((w) => (
        <p key={w} className="alert-error">
          {w}
        </p>
      ))}
      {invoice.note && <p className="text-muted">Lý do: {invoice.note}</p>}

      {!isDraft && <PaymentInfoBox invoiceId={invoice.id} version={`${invoice.total}:${invoice.paid_amount}`} />}

      <div className={styles.actions}>
        {isDraft && !missing && (
          <button
            type="button"
            className="btn btn-primary"
            disabled={pending}
            onClick={() => run(() => sendInvoice(invoice.id))}
          >
            Gửi hóa đơn
          </button>
        )}
        {isDraft && missing && invoice.kind === "monthly" && (
          <button
            type="button"
            className="btn btn-primary"
            disabled={pending}
            onClick={() => {
              const ok = window.confirm(
                `Gửi trước tiền phòng cho phòng ${invoice.room_code}? Hóa đơn gửi đi chỉ có tiền phòng và phí cố định; toàn bộ điện nước (kể cả đồng hồ đã có số) cộng gộp vào lần sau.`,
              );
              if (ok) void run(() => sendRentOnly(invoice.id));
            }}
          >
            Gửi trước tiền phòng
          </button>
        )}
        {isDraft && (
          <button
            type="button"
            className="btn"
            disabled={pending}
            onClick={() => {
              const deposit =
                invoice.kind === "move_in"
                  ? " Hóa đơn này có tiền cọc: hủy thì chưa thu được cọc. Muốn lập lại phải về đúng tháng vào ở rồi bấm “Lập hóa đơn”."
                  : "";
              if (window.confirm(`Hủy hóa đơn nháp của phòng ${invoice.room_code}?${deposit}`)) {
                void run(() => cancelInvoice(invoice.id));
              }
            }}
          >
            Hủy
          </button>
        )}
        {!isDraft && invoice.status !== "paid" && (
          <Link href={`/chu-nha/thanh-toan?y=${period.year}&m=${period.month}`} className="btn btn-primary">
            Ghi nhận tiền
          </Link>
        )}
        {!isDraft && invoice.kind !== "adjustment" && (
          <button type="button" className="btn" aria-expanded={adjusting} onClick={() => setAdjusting(!adjusting)}>
            Điều chỉnh
          </button>
        )}
      </div>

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
                await addAdjustment(invoice.id, {
                  label: label.trim(),
                  amount: amountNumber,
                  note: note.trim(),
                });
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
    </div>
  );
}
