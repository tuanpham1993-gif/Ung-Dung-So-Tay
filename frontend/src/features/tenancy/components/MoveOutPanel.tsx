"use client";

// Báo trả phòng, xem đề xuất hoàn cọc, chốt trả phòng hoặc du di (FR-ROOM-09, BR-20, BR-22).
// Chốt = tất toán (BR-06): ghi chỉ số ngày trả, gửi hóa đơn cuối kỳ, khấu trừ hư hỏng, ra số tiền hoàn.
import { useState } from "react";

import type { ReadingRow } from "@/features/billing/api";
import { getHousehold } from "@/features/setup/api";
import { MoneyField } from "@/features/setup/components/MoneyField";
import { formatVnd } from "@/lib/money";

import {
  getFinalMeters,
  getRefundProposal,
  moveOut,
  recordMoveOutNotice,
  today,
  type MoveOutResult,
  type RefundProposal,
  type Tenancy,
} from "../api";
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
  const [meters, setMeters] = useState<ReadingRow[]>([]);
  const [readings, setReadings] = useState<Record<number, string>>({});
  const [damage, setDamage] = useState("");
  const [damageNote, setDamageNote] = useState("");
  const [cleaningFee, setCleaningFee] = useState(0);
  const [cleaningWaived, setCleaningWaived] = useState(false);
  const [result, setResult] = useState<MoveOutResult | null>(null);
  const notice = useSave();
  const check = useSave();
  const settle = useSave();
  const noteMissing = waived && !note.trim();
  const refund = proposal ? proposal.outcome !== "forfeit" || waived : false;
  const damageAmount = refund ? Number(damage || 0) : 0;
  const damageNoteMissing = damageAmount > 0 && !damageNote.trim();
  const readingError = (m: ReadingRow) => {
    const v = readings[m.meter_id];
    if (!v) return "Nhập chỉ số ngày trả phòng";
    if (Number(v) < m.previous_reading) return `Không được nhỏ hơn chỉ số cũ ${m.previous_reading}`;
    return "";
  };
  const readingsMissing = meters.some((m) => readingError(m));

  if (result) {
    return (
      <div className={styles.panel} aria-live="polite">
        <p className="field-label">Đã chốt trả phòng ngày {vnDate(result.tenancy.end_date ?? endDate)}</p>
        <dl className="stack">
          <div>
            <dt>Hóa đơn cuối kỳ (đã gửi)</dt>
            <dd>
              {result.final_invoice_total < 0
                ? `Nhà trả lại ${formatVnd(-result.final_invoice_total)} (tiền đã thu trước cho ngày chưa ở)`
                : formatVnd(result.final_invoice_total)}
            </dd>
          </div>
          <div>
            <dt>Tiền cọc</dt>
            <dd>
              {result.tenancy.refund_decision === "refund"
                ? `${formatVnd(result.deposit)} – hoàn`
                : `${formatVnd(result.deposit)} – không hoàn`}
            </dd>
          </div>
          {result.penalty_amount > 0 && (
            <div>
              <dt>
                {result.tenancy.refund_waived ? "Phí (có lý do chính đáng)" : "Trừ cọc vì báo trước chưa đủ ngày"}
              </dt>
              <dd>{formatVnd(result.penalty_amount)}</dd>
            </div>
          )}
          {result.damage_deduction > 0 && (
            <div>
              <dt>Khấu trừ hư hỏng</dt>
              <dd>
                {formatVnd(result.damage_deduction)} ({result.tenancy.damage_note})
              </dd>
            </div>
          )}
        </dl>
        {result.still_owed > 0 ? (
          <p className="alert-error">Người thuê còn phải trả: {formatVnd(result.still_owed)}</p>
        ) : (
          <p className={styles.ok}>Trả lại người thuê: {formatVnd(result.refund_amount)}</p>
        )}
        <button type="button" className="btn btn-primary" onClick={() => onMovedOut(result.tenancy)}>
          Xong
        </button>
      </div>
    );
  }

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
            onClick={() =>
              check.run(async () => {
                const [p, m, house] = await Promise.all([
                  getRefundProposal(tenancy.id, endDate),
                  getFinalMeters(tenancy.id, endDate),
                  getHousehold(),
                ]);
                setProposal(p);
                setMeters(m);
                setCleaningFee(house.move_out_cleaning_fee);
              }, "")
            }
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
          {proposal.outcome === "full" ? (
            <p className={styles.ok}>Đề xuất: hoàn cọc (trừ hóa đơn cuối kỳ và hư hỏng nếu có).</p>
          ) : (
            <>
              <p className="alert-error">
                {proposal.reasons.join(". ")}.{" "}
                {proposal.outcome === "late_notice"
                  ? `Đề xuất: trừ ${formatVnd(proposal.penalty)} tiền cọc, hoàn phần còn lại.`
                  : "Đề xuất: không hoàn cọc, hóa đơn cuối kỳ thu riêng."}
              </p>
              <label className={styles.vehicle}>
                <span>
                  Có lý do chính đáng (người nhà mất, nằm viện…):{" "}
                  {proposal.justified_fee > 0 ? `chỉ trừ ${formatVnd(proposal.justified_fee)}` : "hoàn cọc"}
                </span>
                <input
                  type="checkbox"
                  checked={waived}
                  onChange={(e) => setWaived(e.target.checked)}
                  style={{ width: 24, height: 24 }}
                />
              </label>
              {waived && (
                <label className="field-label">
                  Lý do *
                  <textarea
                    className="input"
                    value={note}
                    maxLength={1000}
                    rows={3}
                    aria-invalid={noteMissing}
                    onChange={(e) => setNote(e.target.value)}
                  />
                  {noteMissing && <span className="alert-error">Phải ghi lý do</span>}
                </label>
              )}
            </>
          )}
          {meters.length > 0 && <p className="field-label">Chỉ số ngày trả phòng</p>}
          {meters.map((m) => {
            const error = readings[m.meter_id] !== undefined ? readingError(m) : "";
            return (
              <label key={m.meter_id} className="field-label">
                {m.meter_name} (số cũ {m.previous_reading}) *
                <input
                  className="input"
                  inputMode="numeric"
                  value={readings[m.meter_id] ?? ""}
                  aria-invalid={error ? true : undefined}
                  onChange={(e) => setReadings({ ...readings, [m.meter_id]: e.target.value.replace(/\D/g, "") })}
                />
                {error && <span className="alert-error">{error}</span>}
              </label>
            );
          })}
          {cleaningFee > 0 && (
            <label className={styles.vehicle}>
              <span>Trả phòng sạch như ban đầu (miễn phí vệ sinh {formatVnd(cleaningFee)})</span>
              <input
                type="checkbox"
                checked={cleaningWaived}
                onChange={(e) => setCleaningWaived(e.target.checked)}
                style={{ width: 24, height: 24 }}
              />
            </label>
          )}
          {refund && (
            <>
              <MoneyField
                label="Khấu trừ hư hỏng (đồng)"
                value={damage}
                onChange={setDamage}
                hint="Để trống nếu không có hư hỏng"
                optional
              />
              {damageAmount > 0 && (
                <label className="field-label">
                  Hư hỏng gì *
                  <textarea
                    className="input"
                    value={damageNote}
                    maxLength={1000}
                    rows={2}
                    aria-invalid={damageNoteMissing}
                    onChange={(e) => setDamageNote(e.target.value)}
                  />
                  {damageNoteMissing && <span className="alert-error">Phải ghi hư hỏng khi khấu trừ</span>}
                </label>
              )}
            </>
          )}
          <button
            type="button"
            className="btn btn-primary"
            disabled={settle.pending || noteMissing || readingsMissing || damageNoteMissing}
            onClick={() =>
              settle.run(async () => {
                setResult(
                  await moveOut(tenancy.id, {
                    end_date: endDate,
                    waived,
                    note: note.trim() || null,
                    readings: meters.map((m) => ({ meter_id: m.meter_id, reading: Number(readings[m.meter_id]) })),
                    damage_deduction: damageAmount,
                    damage_note: damageAmount > 0 ? damageNote.trim() : null,
                    cleaning_waived: cleaningWaived,
                  }),
                );
              }, "Đã trả phòng")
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
