"use client";

// Khung "Đã thu": số tiền điền sẵn bằng số còn lại, sửa được khi đóng thiếu; chọn cách trả, ngày thu, ghi chú.
import { useState } from "react";

import { FormField } from "@/components/FormField";
import { ApiError } from "@/lib/api";
import { formatVnd } from "@/lib/money";

import { KIND_LABELS, recordPayment, type CollectionInvoice } from "../api";
import { amountError, METHOD_LABELS, newIdempotencyKey, parseAmount } from "../lib/collect";
import styles from "../styles/Collect.module.css";

type Props = { tenantName: string; invoices: CollectionInvoice[]; onDone: (message: string) => Promise<void> };

const todayVn = () => new Date().toLocaleDateString("sv-SE", { timeZone: "Asia/Ho_Chi_Minh" });

export function PaySheet({ tenantName, invoices, onDone }: Props) {
  const [invoiceId, setInvoiceId] = useState(invoices[0].id);
  const invoice = invoices.find((i) => i.id === invoiceId) ?? invoices[0];
  const refund = invoice.remaining < 0;
  const [amount, setAmount] = useState(Math.abs(invoice.remaining).toLocaleString("vi-VN"));
  const [method, setMethod] = useState<"cash" | "transfer">("cash");
  const [paidOn, setPaidOn] = useState(todayVn);
  const [note, setNote] = useState("");
  const [key, setKey] = useState(newIdempotencyKey); // giữ nguyên khi bấm lại sau lỗi mạng
  const [error, setError] = useState("");
  const [fieldError, setFieldError] = useState("");
  const [pending, setPending] = useState(false);

  function pick(id: number) {
    const next = invoices.find((i) => i.id === id)!;
    setInvoiceId(id);
    setAmount(Math.abs(next.remaining).toLocaleString("vi-VN"));
    setFieldError("");
    setKey(newIdempotencyKey());
  }

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    if (pending) return;
    const value = parseAmount(amount);
    const problem = amountError(value, invoice.remaining);
    if (problem) {
      setFieldError(problem);
      return;
    }
    if (paidOn > todayVn()) {
      setError("Ngày thu không được sau hôm nay");
      return;
    }
    setPending(true);
    setError("");
    try {
      await recordPayment(invoice.id, {
        amount: refund ? -value! : value!,
        method,
        paid_on: paidOn,
        note: note.trim() || undefined,
        idempotency_key: key,
      });
      await onDone(`${refund ? "Đã ghi trả lại" : "Đã ghi thu"} ${formatVnd(value!)} của ${tenantName}`);
    } catch (err) {
      if (err instanceof ApiError && err.status !== 0 && err.status < 500) setKey(newIdempotencyKey());
      setError(err instanceof ApiError ? err.message : "Mất kết nối. Bấm Xác nhận lần nữa, app không ghi trùng.");
    } finally {
      setPending(false);
    }
  }

  return (
    <form className={styles.sheet} onSubmit={submit} noValidate>
      {invoices.length > 1 && (
        <div className={styles.seg} role="radiogroup" aria-label="Hóa đơn">
          {invoices.map((i) => (
            <button
              key={i.id}
              type="button"
              role="radio"
              aria-checked={i.id === invoiceId}
              className={`${styles.segBtn} ${i.id === invoiceId ? styles.segOn : ""}`}
              onClick={() => pick(i.id)}
            >
              {KIND_LABELS[i.kind]} · {formatVnd(Math.abs(i.remaining))}
            </button>
          ))}
        </div>
      )}
      <FormField
        label={refund ? "Số tiền trả lại (đồng)" : "Số tiền đã thu (đồng)"}
        name="amount"
        inputMode="numeric"
        required
        value={amount}
        onChange={(e) => {
          setAmount(e.target.value);
          setFieldError("");
        }}
        error={fieldError}
        hint={`Còn ${formatVnd(Math.abs(invoice.remaining))}. Đóng thiếu thì sửa số này.`}
      />
      <div className={styles.seg} role="radiogroup" aria-label="Cách trả">
        {(["cash", "transfer"] as const).map((m) => (
          <button
            key={m}
            type="button"
            role="radio"
            aria-checked={method === m}
            className={`${styles.segBtn} ${method === m ? styles.segOn : ""}`}
            onClick={() => setMethod(m)}
          >
            {METHOD_LABELS[m]}
          </button>
        ))}
      </div>
      <FormField
        label="Ngày thu"
        name="paid_on"
        type="date"
        required
        max={todayVn()}
        value={paidOn}
        onChange={(e) => setPaidOn(e.target.value)}
      />
      <FormField
        label="Ghi chú"
        name="note"
        optional
        maxLength={500}
        value={note}
        onChange={(e) => setNote(e.target.value)}
      />
      {error && (
        <p role="alert" className="alert-error">
          {error}
        </p>
      )}
      <button type="submit" className="btn btn-primary" disabled={pending}>
        {pending ? "Đang ghi…" : "Xác nhận"}
      </button>
    </form>
  );
}
