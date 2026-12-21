"use client";

// Ngày chốt số điện nước (BR-27). Kỳ chưa gửi hóa đơn nào: đổi ngay. Đã gửi: ghi đề nghị, chủ nhà xác nhận từ kỳ sau.
import { useEffect, useState } from "react";

import {
  cancelClosingDay,
  confirmClosingDay,
  getHousehold,
  updateHousehold,
  type Household,
} from "@/features/setup/api";
import { ApiError } from "@/lib/api";
import { getMe } from "@/lib/auth";

import { vnDate } from "../api";
import styles from "../styles/Billing.module.css";

// Hôm nay theo giờ Việt Nam (như máy chủ), không theo giờ của máy đang dùng.
const isoToday = () =>
  new Date().toLocaleDateString("en-CA", { timeZone: "Asia/Ho_Chi_Minh" });

export function ClosingDayPanel() {
  const [house, setHouse] = useState<Household | null>(null);
  const [day, setDay] = useState("");
  const [editing, setEditing] = useState(false);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [isOwner, setIsOwner] = useState(false);

  useEffect(() => {
    getMe()
      .then((me) => setIsOwner(me.memberships.some((m) => m.role === "owner")))
      .catch(() => setIsOwner(false));
    getHousehold()
      .then((h) => {
        setHouse(h);
        setDay(h.closing_day === null ? "" : String(h.closing_day));
      })
      .catch(() => setHouse(null));
  }, []);

  async function run(
    action: () => Promise<Household>,
    done: (h: Household) => string,
  ) {
    setPending(true);
    setError("");
    setMessage("");
    try {
      const h = await action();
      setHouse(h);
      setDay(h.closing_day === null ? "" : String(h.closing_day));
      setMessage(done(h));
      setEditing(false);
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.message
          : "Không thực hiện được, vui lòng thử lại",
      );
    } finally {
      setPending(false);
    }
  }

  if (!house) return null;
  const due =
    house.pending_closing_day != null && house.pending_closing_from != null;
  const reached = due && house.pending_closing_from! <= isoToday();
  const number = Number(day);
  const valid = Number.isInteger(number) && number >= 1 && number <= 31;
  const tooBig = day !== "" && !valid;

  return (
    <section className={styles.card} aria-label="Ngày chốt">
      <div className={styles.head}>
        <p>
          Ngày chốt số:{" "}
          <span className={styles.strong}>
            {house.closing_day === null
              ? "chưa có (tự ghi ở lần nhập số đầu tiên)"
              : `ngày ${house.closing_day} hằng tháng`}
          </span>
        </p>
        {house.closing_day !== null && !editing && (
          <button
            type="button"
            className="btn"
            onClick={() => setEditing(true)}
          >
            Đổi ngày chốt
          </button>
        )}
      </div>
      {editing && (
        <div className={styles.actions}>
          <label className="field-label">
            Ngày chốt mới (1–31) *
            <input
              className="input"
              inputMode="numeric"
              value={day}
              maxLength={2}
              aria-invalid={tooBig}
              onChange={(e) => setDay(e.target.value.replace(/\D/g, ""))}
            />
            {tooBig && (
              <span className="alert-error">Ngày chốt phải từ 1 đến 31</span>
            )}
          </label>
          <button
            type="button"
            className="btn btn-primary"
            disabled={pending || !valid || number === house.closing_day}
            onClick={() =>
              run(
                () => updateHousehold({ closing_day: number }),
                (h) =>
                  h.pending_closing_day
                    ? `Kỳ này đã gửi hóa đơn nên chưa đổi ngay. Đã ghi đề nghị đổi sang ngày ${h.pending_closing_day}, áp dụng từ ${vnDate(h.pending_closing_from ?? "")}; đến lúc đó bạn xác nhận.`
                    : `Đã đổi ngày chốt sang ngày ${h.closing_day}`,
              )
            }
          >
            Lưu ngày chốt
          </button>
          <button
            type="button"
            className="btn"
            disabled={pending}
            onClick={() => setEditing(false)}
          >
            Bỏ
          </button>
        </div>
      )}
      {due && (
        <div className={styles.notice}>
          <p>
            Đề nghị đổi ngày chốt sang{" "}
            <span className={styles.strong}>
              ngày {house.pending_closing_day}
            </span>
            , áp dụng từ {vnDate(house.pending_closing_from!)}.
            {reached
              ? " Đã đến kỳ áp dụng, bạn có xác nhận đổi không?"
              : " Đến kỳ đó app sẽ hỏi bạn xác nhận."}
          </p>
          {!isOwner && <p>Chỉ chủ nhà xác nhận được việc này.</p>}
          <div className={styles.actions}>
            {isOwner && reached && (
              <button
                type="button"
                className="btn btn-primary"
                disabled={pending}
                onClick={() =>
                  run(
                    confirmClosingDay,
                    (h) => `Đã đổi ngày chốt sang ngày ${h.closing_day}`,
                  )
                }
              >
                Xác nhận đổi
              </button>
            )}
            {isOwner && (
              <button
                type="button"
                className="btn"
                disabled={pending}
                onClick={() =>
                  run(
                    cancelClosingDay,
                    (h) => `Giữ ngày chốt cũ (ngày ${h.closing_day})`,
                  )
                }
              >
                Giữ ngày cũ
              </button>
            )}
          </div>
        </div>
      )}
      {error && (
        <p role="alert" className="alert-error">
          {error}
        </p>
      )}
      {message && <p className={styles.ok}>{message}</p>}
    </section>
  );
}
