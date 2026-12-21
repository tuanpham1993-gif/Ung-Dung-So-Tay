"use client";

// Khung "Chuyển khoản": mã VietQR, ngân hàng, số tài khoản, số tiền, nội dung. Dùng ở màn chủ nhà và trang người thuê.
import { useState } from "react";

import { formatVnd } from "@/lib/money";

import type { BankAccount, QrMissing } from "../api";
import styles from "../styles/Billing.module.css";

const MISSING: Record<QrMissing, string> = {
  no_bank: "Chưa có mã QR vì nhà chưa cài tài khoản nhận tiền. Chuyển khoản theo nội dung bên dưới.",
  no_amount: "Hóa đơn này không còn số tiền phải đóng.",
  not_sent: "Hóa đơn chưa gửi nên chưa có mã chuyển khoản.",
  no_code: "Hóa đơn này gửi từ trước nên chưa có mã chuyển khoản. Người có quyền sửa mở lại hóa đơn để cấp mã.",
};

type Props = {
  bank: BankAccount | null;
  transferCode: string | null;
  amountDue: number;
  qrSvg: string | null;
  qrMissing: QrMissing | null;
};

export function CopyButton({ text, label }: { text: string; label: string }) {
  const [state, setState] = useState<"" | "ok" | "fail">("");
  async function copy() {
    try {
      await navigator.clipboard.writeText(text);
      setState("ok");
    } catch {
      setState("fail"); // trình duyệt chặn: báo để người dùng tự chép
    }
    setTimeout(() => setState(""), 2500);
  }
  return (
    <button type="button" className="btn" onClick={copy}>
      {state === "ok" ? "Đã sao chép" : state === "fail" ? "Không sao chép được, hãy tự chép" : label}
    </button>
  );
}

export function PaymentCard({ bank, transferCode, amountDue, qrSvg, qrMissing }: Props) {
  return (
    <section className={styles.paymentCard} aria-label="Chuyển khoản">
      {qrSvg ? (
        // SVG do máy chủ của chính mình tạo từ chuỗi VietQR, không lấy từ người dùng.
        <div className={styles.qr} role="img" aria-label="Mã VietQR" dangerouslySetInnerHTML={{ __html: qrSvg }} />
      ) : (
        qrMissing && <p className="text-muted">{MISSING[qrMissing]}</p>
      )}
      <div className={styles.paymentText}>
        <p className={styles.strong}>Chuyển khoản</p>
        {bank && (
          <>
            <p>
              {bank.bank_name} · <span className={styles.strong}>{bank.account_no}</span>
            </p>
            {bank.account_name && <p className="text-muted">Chủ tài khoản: {bank.account_name}</p>}
          </>
        )}
        <p>
          Số tiền còn phải đóng: <span className={styles.strong}>{formatVnd(amountDue)}</span>
        </p>
        {transferCode && (
          <p>
            Nội dung: <span className={styles.strong}>{transferCode}</span>
          </p>
        )}
        {qrSvg && <p className="text-muted">Quét mã bằng app ngân hàng là đúng số tiền và nội dung.</p>}
        {transferCode && <CopyButton text={transferCode} label="Sao chép nội dung" />}
      </div>
    </section>
  );
}
