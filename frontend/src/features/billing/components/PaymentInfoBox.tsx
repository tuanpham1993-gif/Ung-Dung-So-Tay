"use client";

// Khung VietQR trong chi tiết hóa đơn của chủ nhà, kèm nút sao chép đường dẫn gửi người thuê (BR-30).
import { useEffect, useState } from "react";

import { ApiError } from "@/lib/api";

import { assignTransferCode, getPaymentInfo, type PaymentInfo } from "../api";
import { CopyButton, PaymentCard } from "./PaymentCard";

/** `version` đổi khi hóa đơn đổi số đã thu hoặc tổng: tải lại để QR theo số còn nợ mới. */
export function PaymentInfoBox({ invoiceId, version }: { invoiceId: number; version: string }) {
  const [info, setInfo] = useState<PaymentInfo | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;
    getPaymentInfo(invoiceId)
      // Hóa đơn gửi từ trước chưa có mã: thử cấp (người chỉ xem bị từ chối thì giữ thông báo)
      .then((data) => (data.qr_missing === "no_code" ? assignTransferCode(invoiceId).catch(() => data) : data))
      .then((data) => {
        if (!cancelled) setInfo(data);
      })
      .catch((err) => {
        if (!cancelled) setError(err instanceof ApiError ? err.message : "Không tải được thông tin chuyển khoản");
      });
    return () => {
      cancelled = true;
    };
  }, [invoiceId, version]);

  if (error) {
    return (
      <p role="alert" className="alert-error">
        {error}
      </p>
    );
  }
  if (!info) return <p className="text-muted">Đang tải mã chuyển khoản...</p>;
  return (
    <>
      <PaymentCard
        bank={info.bank}
        transferCode={info.transfer_code}
        amountDue={info.amount_due}
        qrSvg={info.qr_svg}
        qrMissing={info.qr_missing}
      />
      {info.public_path && (
        <CopyButton text={`${window.location.origin}${info.public_path}`} label="Sao chép đường dẫn gửi người thuê" />
      )}
    </>
  );
}
