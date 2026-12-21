"use client";

// Lập, xem trước, gửi hóa đơn của kỳ (FR-ROOM-04, BR-03, BR-04, BR-14, BR-21).
// Việc chính: mở màn → "Lập hóa đơn" → "Gửi tất cả" (3 thao tác).
import { useCallback, useEffect, useRef, useState } from "react";

import { ApiError } from "@/lib/api";
import { formatVnd } from "@/lib/money";

import {
  defaultPeriod,
  generateInvoices,
  getPeriod,
  KIND_LABELS,
  listInvoices,
  sendAll,
  shiftPeriod,
  vnDate,
  type Invoice,
  type Period,
} from "../api";
import styles from "../styles/Billing.module.css";
import { InvoiceDetail, StatusPill } from "./InvoiceDetail";
import { PeriodBar } from "./PeriodBar";


export function InvoicesScreen() {
  const [ym, setYm] = useState(defaultPeriod);
  const [period, setPeriod] = useState<Period | null>(null);
  const [invoices, setInvoices] = useState<Invoice[] | null>(null);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const detailRef = useRef<HTMLElement>(null);
  const latestLoad = useRef(0);

  const load = useCallback(async () => {
    setError("");
    const request = ++latestLoad.current;
    try {
      const [p, list] = await Promise.all([getPeriod(ym.year, ym.month), listInvoices(ym.year, ym.month)]);
      // Đã đổi kỳ trong lúc tải: bỏ kết quả cũ, không để số của tháng trước đè lên.
      if (request !== latestLoad.current) return;
      setPeriod(p);
      setInvoices(list);
    } catch (err) {
      if (request !== latestLoad.current) return;
      setError(err instanceof ApiError ? err.message : "Không tải được hóa đơn của kỳ");
    }
  }, [ym]);
  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  const shift = (delta: number) => {
    setInvoices(null);
    setSelectedId(null);
    setMessage("");
    setYm((p) => shiftPeriod(p, delta));
  };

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
  const main = (invoices ?? []).filter((i) => i.kind !== "adjustment");
  const sum = main.reduce((s, i) => s + i.total, 0);
  // Chỉ ghi hạn đóng ở đầu trang khi mọi hóa đơn cùng một hạn.
  const dueDate = main.every((i) => i.due_date === main[0]?.due_date) ? main[0]?.due_date : null;
  const selected = invoices?.find((i) => i.id === selectedId) ?? invoices?.[0];

  function select(id: number) {
    setSelectedId(id);
    // Điện thoại: khung chi tiết nằm dưới bảng, cuộn tới cho thấy.
    requestAnimationFrame(() => detailRef.current?.scrollIntoView({ block: "nearest", behavior: "smooth" }));
  }

  return (
    <div className="stack">
      {invoices && invoices.length > 0 && (
        <p className="text-muted">
          {main.length} hóa đơn · Tổng <span className={styles.strong}>{formatVnd(sum)}</span>
          {dueDate ? ` · Hạn đóng ${vnDate(dueDate)}` : ""}
        </p>
      )}
      <PeriodBar {...ym} period={period} onShift={shift} />

      <div className={styles.toolbar}>
        <div className={styles.legend}>
          <span>Màu trạng thái:</span>
          {(["draft", "sent", "partially_paid", "paid", "overdue"] as const).map((status) => (
            <StatusPill key={status} status={status} />
          ))}
        </div>
        <div className={styles.actions}>
          <button
            type="button"
            className={`btn ${drafts.length ? "" : "btn-primary"}`}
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
              Gửi {ready.length} hóa đơn nháp
            </button>
          )}
        </div>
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
      {invoices && selected && (
        <div className={styles.columns}>
          <div className={styles.tableWrap}>
            <table className={styles.table}>
              <thead>
                <tr>
                  <th scope="col">Phòng</th>
                  <th scope="col" className={styles.money}>
                    Số tiền
                  </th>
                  <th scope="col">Trạng thái</th>
                  <th scope="col" className={styles.paidColumn}>
                    Đã thu
                  </th>
                </tr>
              </thead>
              <tbody>
                {invoices.map((inv) => (
                  <tr
                    key={inv.id}
                    className={inv.id === selected.id ? styles.selected : undefined}
                    onClick={() => select(inv.id)}
                  >
                    <th scope="row">
                      <button type="button" className={styles.roomButton} aria-pressed={inv.id === selected.id}>
                        {inv.room_code}
                      </button>
                      <span className={styles.tenant}>
                        {inv.tenant_name}
                        {inv.kind !== "monthly" ? ` · ${KIND_LABELS[inv.kind]}` : ""}
                      </span>
                    </th>
                    <td className={styles.money}>{formatVnd(inv.total)}</td>
                    <td>
                      <StatusPill status={inv.display_status} />
                      {inv.status === "draft" && inv.warnings.length > 0 && (
                        <span className={styles.tenant}>Chờ số</span>
                      )}
                    </td>
                    <td className={styles.paidColumn}>{inv.paid_amount > 0 ? formatVnd(inv.paid_amount) : "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <aside className={styles.detail} ref={detailRef} aria-label={`Hóa đơn phòng ${selected.room_code}`}>
            <InvoiceDetail
              key={selected.id}
              invoice={selected}
              period={ym}
              onChanged={() => {
                setMessage("");
                return load();
              }}
            />
          </aside>
        </div>
      )}

    </div>
  );
}
