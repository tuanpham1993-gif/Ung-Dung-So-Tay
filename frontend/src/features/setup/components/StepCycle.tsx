"use client";

// Bước 5: chu kỳ thu tiền và điều kiện hoàn cọc, rồi xem trước một hóa đơn mẫu và hoàn tất. FR-SET-01, FR-SET-07.
import { useEffect, useState } from "react";

import { DayField } from "@/components/DayField";
import { FieldLabel } from "@/components/FieldLabel";
import { ApiError } from "@/lib/api";
import { formatVnd } from "@/lib/money";

import {
  completeSetup,
  listFeePrices,
  listFees,
  listBanks,
  previewInvoice,
  updateHousehold,
  type Household,
  type HouseholdPatch,
  type Preview,
  type Room,
  type VehicleType,
} from "../api";
import styles from "../styles/Setup.module.css";
import {
  CLEANING_FEES,
  exitFeeChoices,
  MIN_STAY_MONTHS,
  money,
  NOTICE_DAYS,
  PENALTY_PERCENTS,
} from "../lib/cycle-choices";
import { SelectField } from "./SelectField";

type Props = { household: Household; rooms: Room[]; vehicles: VehicleType[]; onBack: () => void; onDone: () => void };

const DAY_FIELDS = [
  ["reminder_day", "Ngày nhắc đóng tiền"],
  ["utility_bill_reminder_day", "Ngày nhắc nhập hóa đơn điện lực"],
] as const;

const toNum = (v: string): number | null => (v === "" ? null : Number(v));

export function StepCycle({ household, rooms, vehicles, onBack, onDone }: Props) {
  const [form, setForm] = useState({
    due_days: String(household.due_days ?? "3"),
    reminder_day: String(household.reminder_day ?? ""),
    utility_bill_reminder_day: String(household.utility_bill_reminder_day ?? ""),
    refund_notice_days: String(household.refund_notice_days ?? ""),
    refund_min_stay_months: String(household.refund_min_stay_months ?? ""),
    move_out_cleaning_fee: household.move_out_cleaning_fee ? String(household.move_out_cleaning_fee) : "",
    no_notice_penalty_percent: String(household.no_notice_penalty_percent ?? ""),
    justified_exit_fee: household.justified_exit_fee ? String(household.justified_exit_fee) : "",
    prepaid_refund_mode: household.prepaid_refund_mode,
    rounding: household.rounding,
    utility_variance_mode: household.utility_variance_mode,
    bank_code: household.bank_code ?? "",
    bank_account_no: household.bank_account_no ?? "",
    bank_account_name: household.bank_account_name ?? "",
  });
  const rental = rooms.filter((r) => r.type === "rental");
  const [saved, setSaved] = useState(false);
  const [sample, setSample] = useState({ room: String(rental[0]?.id ?? ""), electric: "100", water: "5", people: "1" });
  const [carCounts, setCarCounts] = useState<Record<number, string>>({});
  const [preview, setPreview] = useState<Preview | null>(null);
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);
  const [banks, setBanks] = useState<{ code: string; name: string }[]>([]);
  useEffect(() => {
    listBanks()
      .then(setBanks)
      .catch(() => setBanks([])); // không tải được danh sách: vẫn lưu được các ô khác
  }, []);

  const set = (key: keyof typeof form, value: string) => setForm({ ...form, [key]: value });

  // Giá phòng cao nhất đã đặt: mức trần của "chỉ trừ khi có lý do chính đáng".
  const [maxRent, setMaxRent] = useState(0);
  const [rentError, setRentError] = useState(false);
  useEffect(() => {
    let cancelled = false;
    listFees()
      .then(async (fees) => {
        const rent = fees.find((fee) => fee.is_rent);
        if (!rent) return;
        const prices = await listFeePrices(rent.id);
        if (!cancelled) setMaxRent(Math.max(rent.current_unit_price ?? 0, ...prices.map((p) => p.unit_price)));
      })
      .catch(() => {
        if (!cancelled) setRentError(true); // không đọc được giá phòng: chỉ hiện mức tối thiểu và báo rõ
      });
    return () => {
      cancelled = true;
    };
  }, []);

  async function run(action: () => Promise<void>) {
    setPending(true);
    setError("");
    try {
      await action();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Không thực hiện được, vui lòng thử lại");
    } finally {
      setPending(false);
    }
  }

  const save = () =>
    run(async () => {
      const patch: HouseholdPatch = {
        due_days: toNum(form.due_days),
        reminder_day: toNum(form.reminder_day),
        utility_bill_reminder_day: toNum(form.utility_bill_reminder_day),
        refund_notice_days: toNum(form.refund_notice_days),
        refund_min_stay_months: toNum(form.refund_min_stay_months),
        move_out_cleaning_fee: Number(form.move_out_cleaning_fee || 0),
        no_notice_penalty_percent: toNum(form.no_notice_penalty_percent),
        justified_exit_fee: Number(form.justified_exit_fee || 0),
        prepaid_refund_mode: form.prepaid_refund_mode,
        rounding: form.rounding,
        utility_variance_mode: form.utility_variance_mode,
        bank_code: form.bank_code.trim() || null,
        bank_account_no: form.bank_account_no.trim() || null,
        bank_account_name: form.bank_account_name.trim() || null,
      };
      await updateHousehold(patch);
      setSaved(true);
    });

  const showPreview = () =>
    run(async () => {
      const vehiclesMap = Object.fromEntries(
        Object.entries(carCounts)
          .filter(([, n]) => Number(n) > 0)
          .map(([id, n]) => [id, Number(n)]),
      );
      setPreview(
        await previewInvoice({
          room_id: Number(sample.room),
          electric_units: Number(sample.electric) || 0,
          water_units: Number(sample.water) || 0,
          people: Number(sample.people) || 0,
          vehicles: vehiclesMap,
        }),
      );
    });

  const finish = () =>
    run(async () => {
      await completeSetup();
      onDone();
    });

  const numField = (key: keyof typeof form, label: string, hint?: string) => (
    <div className="field" key={key}>
      <label className="field-label">
        <FieldLabel optional>{label}</FieldLabel>
        <input
          className="input"
          style={{ display: "block", width: "100%" }}
          inputMode="numeric"
          value={form[key]}
          onChange={(e) => set(key, e.target.value.replace(/\D/g, ""))}
        />
      </label>
      {hint && <p className="field-hint">{hint}</p>}
    </div>
  );

  return (
    <section className="stack">
      <h2 className="page-title">Chu kỳ thu tiền</h2>
      <p className="text-muted">Mọi ô ở bước này đều không bắt buộc, bạn có thể để trống và cài sau. Ngày: gõ số hoặc bấm Lịch để chọn.</p>
      <p className="text-muted">
        Tiền phòng thu trước theo tháng; điện nước, wifi, rác, giữ xe thu sau. Ngày chốt số được ghi ở lần nhập chỉ số
        đầu tiên.
      </p>
      {numField("due_days", "Hạn đóng: mấy ngày sau khi gửi hóa đơn", "Ví dụ 3: gửi ngày 10/4 thì hạn 13/4. Tối đa 60.")}
      <div className={styles.row}>
        {DAY_FIELDS.map(([k, label]) => (
          <DayField key={k} label={label} value={form[k]} onChange={(v) => set(k, v)} optional />
        ))}
      </div>

      <label className="field">
        <span className="field-label">Trả phòng giữa tháng: tiền phòng đã thu cho những ngày chưa ở</span>
        <select
          className={styles.select}
          value={form.prepaid_refund_mode}
          onChange={(e) => set("prepaid_refund_mode", e.target.value)}
        >
          <option value="refund_by_days">Hoàn lại theo ngày chưa ở</option>
          <option value="no_refund">Không hoàn</option>
        </select>
      </label>
      <label className="field">
        <span className="field-label">Làm tròn</span>
        <select className={styles.select} value={form.rounding} onChange={(e) => set("rounding", e.target.value)}>
          <option value="none">Không làm tròn</option>
          <option value="total">Làm tròn tổng hóa đơn đến 1.000đ</option>
          <option value="line">Làm tròn từng dòng đến 1.000đ (vd 52.500 → 53.000)</option>
        </select>
      </label>
      <label className="field">
        <span className="field-label">Phần điện chênh lệch (điện dùng chung, hao hụt)</span>
        <select
          className={styles.select}
          value={form.utility_variance_mode}
          onChange={(e) => set("utility_variance_mode", e.target.value)}
        >
          <option value="owner_bears">Chủ nhà chịu</option>
          <option value="split_by_usage">Chia thêm cho các phòng theo số điện</option>
        </select>
      </label>

      <div className={styles.group}>
        <p className={styles.groupTitle}>Điều kiện hoàn tiền cọc</p>
        <div className={styles.row}>
          <SelectField
            label="Báo trước tối thiểu"
            value={form.refund_notice_days}
            onChange={(v) => set("refund_notice_days", v)}
            choices={NOTICE_DAYS}
            savedLabel={(v) => `${v} ngày`}
          />
          <SelectField
            label="Ở tối thiểu"
            value={form.refund_min_stay_months}
            onChange={(v) => set("refund_min_stay_months", v)}
            choices={MIN_STAY_MONTHS}
            savedLabel={(v) => `${v} tháng`}
          />
        </div>
        <p className="field-hint">
          Để trống một trong hai ô trên thì không áp dụng điều kiện hoàn cọc theo ngày báo và thời gian ở.
        </p>
        <SelectField
          label="Ở đủ tháng nhưng báo trước chưa đủ ngày: trừ"
          value={form.no_notice_penalty_percent}
          onChange={(v) => set("no_notice_penalty_percent", v)}
          choices={PENALTY_PERCENTS}
          savedLabel={(v) => `${v}% tiền cọc`}
          blankLabel="Không đặt (mất hết cọc)"
          hint="Phần còn lại vẫn hoàn."
        />
        <SelectField
          label="Có lý do chính đáng: chỉ trừ"
          value={form.justified_exit_fee}
          onChange={(v) => set("justified_exit_fee", v)}
          choices={exitFeeChoices(maxRent)}
          savedLabel={(v) => money(Number(v))}
          hint={
            rentError
              ? "Không đọc được giá phòng nên chỉ có mức 300.000đ; tải lại trang để thử lại."
              : maxRent > 0
                ? "Từ 300.000đ đến mức giá phòng cao nhất của nhà. Ví dụ phí môi giới tìm người mới; chủ nhà chọn khi chốt trả phòng và phải ghi lý do."
                : "Chưa đặt giá phòng nên chỉ có mức 300.000đ; đặt giá phòng ở bước trước để có thêm mức. Chủ nhà chọn khi chốt trả phòng và phải ghi lý do."
          }
        />
        <SelectField
          label="Phí vệ sinh khi trả phòng"
          value={form.move_out_cleaning_fee}
          onChange={(v) => set("move_out_cleaning_fee", v)}
          choices={CLEANING_FEES}
          savedLabel={(v) => money(Number(v))}
          hint="Cộng vào hóa đơn cuối kỳ; miễn khi người thuê trả phòng sạch như ban đầu."
        />
      </div>

      <div className={styles.group}>
        <p className={styles.groupTitle}>Tài khoản nhận tiền phòng (tùy chọn)</p>
        <div className="field">
          <label className="field-label">
            <FieldLabel optional>Ngân hàng</FieldLabel>
            <select
              className="input"
              style={{ display: "block", width: "100%" }}
              value={banks.some((b) => b.code === form.bank_code) ? form.bank_code : ""}
              onChange={(e) => set("bank_code", e.target.value)}
            >
              <option value="">Chọn ngân hàng</option>
              {banks.map((b) => (
                <option key={b.code} value={b.code}>
                  {b.name}
                </option>
              ))}
            </select>
          </label>
          {form.bank_code && banks.length > 0 && !banks.some((b) => b.code === form.bank_code) && (
            <p className="field-hint">
              Đã lưu “{form.bank_code}” từ trước nhưng chưa khớp danh sách; hãy chọn lại để có mã QR chuyển khoản.
            </p>
          )}
        </div>
        {(["bank_account_no", "bank_account_name"] as const).map((k) => (
          <div className="field" key={k}>
            <label className="field-label">
              <FieldLabel optional>{{ bank_account_no: "Số tài khoản", bank_account_name: "Tên chủ tài khoản" }[k]}</FieldLabel>
              <input
                className="input"
                style={{ display: "block", width: "100%" }}
                value={form[k]}
                onChange={(e) => set(k, e.target.value)}
              />
            </label>
          </div>
        ))}
      </div>

      {error && (
        <p role="alert" className="alert-error">
          {error}
        </p>
      )}
      {!saved && (
        <div className={styles.nav}>
          <button type="button" className={`btn ${styles.btnSecondary}`} onClick={onBack}>
            Quay lại
          </button>
          <button type="button" className="btn btn-primary" disabled={pending} onClick={save}>
            {pending ? "Đang lưu..." : "Lưu và xem hóa đơn mẫu"}
          </button>
        </div>
      )}

      {saved && (
        <div className={styles.group}>
          <h2 className="page-title">Xem trước hóa đơn mẫu</h2>
          {rental.length === 0 ? (
            <p className="field-warn">Chưa có phòng cho thuê để xem trước.</p>
          ) : (
            <>
              <label className="field">
                <span className="field-label">Phòng</span>
                <select
                  className={styles.select}
                  value={sample.room}
                  onChange={(e) => setSample({ ...sample, room: e.target.value })}
                >
                  {rental.map((r) => (
                    <option key={r.id} value={r.id}>
                      {r.code}
                    </option>
                  ))}
                </select>
              </label>
              <div className={styles.row}>
                {(
                  [
                    ["electric", "Số điện dùng"],
                    ["water", "Số khối nước"],
                    ["people", "Số người ở"],
                  ] as const
                ).map(([k, label]) => (
                  <div className="field" key={k}>
                    <label className="field-label">
                      {label}
                      <input
                        className="input"
                        style={{ display: "block", width: "100%" }}
                        inputMode="numeric"
                        value={sample[k]}
                        onChange={(e) => setSample({ ...sample, [k]: e.target.value.replace(/\D/g, "") })}
                      />
                    </label>
                  </div>
                ))}
                {vehicles
                  .filter((v) => v.active)
                  .map((v) => (
                    <div className="field" key={v.id}>
                      <label className="field-label">
                        Số {v.name.toLowerCase()}
                        <input
                          className="input"
                          style={{ display: "block", width: "100%" }}
                          inputMode="numeric"
                          value={carCounts[v.id] ?? ""}
                          onChange={(e) => setCarCounts({ ...carCounts, [v.id]: e.target.value.replace(/\D/g, "") })}
                        />
                      </label>
                    </div>
                  ))}
              </div>
              <button type="button" className={`btn ${styles.btnSecondary}`} disabled={pending} onClick={showPreview}>
                Xem hóa đơn mẫu
              </button>
            </>
          )}
          {preview && (
            <>
              <table className={styles.previewTable}>
                <tbody>
                  {preview.lines.map((l) => (
                    <tr key={l.fee_id}>
                      <td>
                        {l.name}
                        {l.quantity !== null && l.calc_method !== "per_room" && l.calc_method !== "fixed"
                          ? ` × ${l.quantity}`
                          : ""}
                        {l.note && (
                          <>
                            <br />
                            <span className="text-muted">{l.note}</span>
                          </>
                        )}
                      </td>
                      <td className={styles.amount}>{l.amount === null ? "—" : formatVnd(l.amount)}</td>
                    </tr>
                  ))}
                  <tr className={styles.total}>
                    <td>Tổng cộng{preview.rounded ? " (đã làm tròn)" : ""}</td>
                    <td className={styles.amount}>{formatVnd(preview.total)}</td>
                  </tr>
                </tbody>
              </table>
              {preview.incomplete && (
                <p className="field-warn">
                  Còn khoản chưa tính được (chưa có giá hoặc chờ hóa đơn điện lực), tổng chưa đầy đủ.
                </p>
              )}
            </>
          )}
          <div className={styles.nav}>
            <button type="button" className={`btn ${styles.btnSecondary}`} onClick={() => setSaved(false)}>
              Sửa cài đặt
            </button>
            <button type="button" className="btn btn-primary" disabled={pending} onClick={finish}>
              Hoàn tất thiết lập
            </button>
          </div>
        </div>
      )}
    </section>
  );
}
