"use client";

// Trang người thuê xem hóa đơn bằng đường dẫn riêng, không cần đăng nhập (BR-30).
import { useEffect, useState } from "react";

import { LogoHouse } from "@/components/brand-mark";
import { ApiError } from "@/lib/api";
import { formatVnd } from "@/lib/money";

import { getPublicInvoice, KIND_LABELS, vnDate, type PublicInvoice as Data } from "../api";
import styles from "../styles/Billing.module.css";
import { PaymentCard } from "./PaymentCard";
import { StatusPill } from "./InvoiceDetail";

const num = (v: unknown) => (typeof v === "number" ? v.toLocaleString("vi-VN") : "?");

function detail(line: Data["lines"][number]): string {
  const d = line.detail ?? {};
  if (typeof d.usage === "number") {
    const unit = d.meter_type === "water" ? "khối" : "số";
    return `${num(d.previous)} → ${num(d.reading)} · ${num(line.quantity)} ${unit} × ${formatVnd(line.unit_price)}`;
  }
  if (line.days !== null && line.period_days !== null) {
    return `${formatVnd(line.quantity * line.unit_price)} × ${line.days}/${line.period_days} ngày`;
  }
  if (line.quantity > 1) return `${line.quantity} × ${formatVnd(line.unit_price)}`;
  return "";
}

export function PublicInvoice({ token }: { token: string }) {
  const [data, setData] = useState<Data | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getPublicInvoice(token)
      .then(setData)
      .catch((err) => {
        // Mọi lỗi xem như "không tìm thấy" để không lộ hóa đơn có tồn tại hay không.
        setError(
          err instanceof ApiError && err.status === 429
            ? err.message
            : "Không tìm thấy hóa đơn. Đường dẫn có thể đã hết hiệu lực, hãy hỏi lại chủ nhà.",
        );
      });
  }, [token]);

  return (
    <main className="container-narrow stack">
      <div className={styles.head}>
        <LogoHouse className={styles.publicLogo} />
        <p className={styles.strong}>Sổ tay Nhà mình</p>
      </div>
      {error && (
        <p role="alert" className="alert-error">
          {error}
        </p>
      )}
      {!data && !error && <p className="text-muted">Đang tải...</p>}
      {data && (
        <>
          <div className={styles.head}>
            <h1 className="page-title">
              Phòng {data.room_code} · {data.tenant_name}
            </h1>
            <StatusPill status={data.display_status} />
          </div>
          <p className="text-muted">
            {KIND_LABELS[data.kind]}
            {data.due_date ? ` · hạn đóng ${vnDate(data.due_date)}` : ""}
          </p>
          <div>
            {data.lines.map((line, i) => (
              <div key={i} className={styles.line}>
                <span>
                  {line.label}
                  <br />
                  <span className={styles.lineDetail}>{detail(line)}</span>
                </span>
                <span className={styles.nowrap}>{formatVnd(line.amount)}</span>
              </div>
            ))}
            {data.rounding_adjustment !== 0 && (
              <div className={styles.line}>
                <span>Làm tròn</span>
                <span>{formatVnd(data.rounding_adjustment)}</span>
              </div>
            )}
          </div>
          <p className={styles.total}>
            <span>Tổng cộng</span>
            <span>{formatVnd(data.total)}</span>
          </p>
          {data.paid_amount > 0 && <p className="text-muted">Đã đóng {formatVnd(data.paid_amount)}</p>}
          <PaymentCard
            bank={data.bank}
            transferCode={data.transfer_code}
            amountDue={data.amount_due}
            qrSvg={data.qr_svg}
            qrMissing={data.qr_missing}
          />
        </>
      )}
    </main>
  );
}
