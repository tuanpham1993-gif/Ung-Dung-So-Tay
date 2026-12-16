"use client";

// Báo trả phòng, xem đề xuất hoàn cọc, chốt trả phòng hoặc du di (FR-ROOM-09, BR-20, BR-22).
// Số tiền hoàn cụ thể (cọc − nợ hóa đơn cuối kỳ) tính ở bước tất toán, làm cùng hóa đơn tháng (F07).
import { useState } from "react";

import { formatVnd } from "@/lib/money";

import { getRefundProposal, moveOut, recordMoveOutNotice, today, type RefundProposal, type Tenancy } from "../api";
import styles from "../styles/Tenancy.module.css";
import { useSave } from "./useSave";

type Props = {
  tenancy: Tenancy;
  onNoticed: (t: Tenancy) => void;
  onMovedOut: (t: Tenancy) => void;
};

const vnDate = (iso: string) => iso.split("-").reverse().join("/");

export function MoveOutPanel({ tenancy, onNoticed, onMovedOut }: Props) {
  const [noticeDate, setNoticeDate] = useState(tenancy.notice_date ?? today());
  const [endDate, setEndDate] = useState(today());
  const [proposal, setProposal] = useState<RefundProposal | null>(null);
  const [waived, setWaived] = useState(false);
  const [note, setNote] = useState("");
  const notice = useSave();
  const check = useSave();
  const settle = useSave();
  const noteMissing = waived && !note.trim();

  return (
    <div className={styles.panel}>
      <p className="field-label">Trả phòng</p>

      <label className="field-label">
        Ngày người thuê báo trả phòng *
        <input
          className="input"
          type="date"
          value={noticeDate}
          max={today()}
          min={tenancy.start_date}
          onChange={(e) => setNoticeDate(e.target.value)}
        />
      </label>
      <button
        type="button"
        className={`btn ${tenancy.notice_date ? styles.secondary : "btn-primary"}`}
        disabled={notice.pending || !noticeDate}
        onClick={() =>
          notice.run(async () => {
            onNoticed(await recordMoveOutNotice(tenancy.id, noticeDate));
            setProposal(null);
          }, "Đã ghi ngày báo")
        }
      >
        {tenancy.notice_date ? "Sửa ngày báo" : "Ghi ngày báo"}
      </button>
      {notice.error && (
        <p role="alert" className="alert-error">
          {notice.error}
        </p>
      )}
      {notice.done && <p className={styles.ok}>{notice.done}</p>}

      {tenancy.notice_date && (
        <>
          <label className="field-label">
            Ngày trả phòng *
            <input
              className="input"
              type="date"
              value={endDate}
              min={tenancy.notice_date}
              max={today()}
              onChange={(e) => {
                setEndDate(e.target.value);
                setProposal(null);
              }}
            />
          </label>
          <button
            type="button"
            className="btn btn-primary"
            disabled={check.pending || !endDate}
            onClick={() => check.run(async () => setProposal(await getRefundProposal(tenancy.id, endDate)), "")}
          >
            Xem đề xuất hoàn cọc
          </button>
          {check.error && (
            <p role="alert" className="alert-error">
              {check.error}
            </p>
          )}
        </>
      )}

      {proposal && (
        <div className="stack" aria-live="polite">
          <p>
            Báo trước {proposal.notice_days} ngày (cần {proposal.min_notice_days}) · ở {proposal.months_stayed} tháng
            (cần {proposal.min_stay_months}) · cọc {formatVnd(proposal.deposit)}
          </p>
          {proposal.eligible ? (
            <p className={styles.ok}>Đề xuất: hoàn cọc. Số tiền hoàn trừ nợ hóa đơn cuối kỳ khi tất toán.</p>
          ) : (
            <>
              <p className="alert-error">Đề xuất: không hoàn cọc. {proposal.reasons.join(". ")}.</p>
              <label className={styles.vehicle}>
                <span>Du di: vẫn hoàn cọc</span>
                <input
                  type="checkbox"
                  checked={waived}
                  onChange={(e) => setWaived(e.target.checked)}
                  style={{ width: 24, height: 24 }}
                />
              </label>
              {waived && (
                <label className="field-label">
                  Lý do du di *
                  <textarea
                    className="input"
                    value={note}
                    maxLength={1000}
                    rows={3}
                    aria-invalid={noteMissing}
                    onChange={(e) => setNote(e.target.value)}
                  />
                  {noteMissing && <span className="alert-error">Phải ghi lý do khi du di</span>}
                </label>
              )}
            </>
          )}
          <button
            type="button"
            className="btn btn-primary"
            disabled={settle.pending || noteMissing}
            onClick={() =>
              settle.run(
                async () =>
                  onMovedOut(
                    await moveOut(tenancy.id, {
                      end_date: endDate,
                      waived,
                      note: note.trim() || null,
                    }),
                  ),
                "Đã trả phòng",
              )
            }
          >
            Chốt trả phòng ngày {vnDate(proposal.end_date)}
          </button>
          {settle.error && (
            <p role="alert" className="alert-error">
              {settle.error}
            </p>
          )}
        </div>
      )}
    </div>
  );
}
