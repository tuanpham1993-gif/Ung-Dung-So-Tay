"use client";

import { useCallback, useEffect, useState } from "react";

import { FieldError, FieldLabel } from "@/components/FieldLabel";
import { ApiError } from "@/lib/api";
import { formatVnd } from "@/lib/money";
import { focusFirstError, needed, requireFields, type Errors } from "@/lib/validate";

import {
  currentPeriodStart,
  copyFeesFromRoom,
  deleteFeePrice,
  getResolvedPrices,
  listAllFees,
  listFeePrices,
  setFeePrice,
  setRoomFee,
  updateFee,
  type CalcMethod,
  type FeePrice,
  type FeeTemplate,
  type Room,
} from "../api";
import editStyles from "../styles/Edit.module.css";
import styles from "../styles/Setup.module.css";
import { MoneyField } from "./MoneyField";
import { useSave } from "./useSave";

const CALC_LABELS: Record<CalcMethod, string> = {
  meter: "Theo chỉ số đồng hồ",
  utility_bill_split: "Chia theo hóa đơn điện lực",
  per_person: "Theo số người",
  per_room: "Theo phòng",
  per_vehicle: "Theo xe",
  fixed: "Khoán cố định",
  one_time: "Thu một lần",
};
// Giá xe nằm ở loại xe, tiền điện chia theo hóa đơn điện lực không có đơn giá (BR-14, BR-16).
const NO_PRICE = new Set<CalcMethod>(["utility_bill_split", "per_vehicle"]);

const monthOf = (isoDate: string) => `${isoDate.slice(5, 7)}/${isoDate.slice(0, 4)}`;

function PriceEditor({ fee, rooms, onChanged }: { fee: FeeTemplate; rooms: Room[]; onChanged: () => Promise<void> }) {
  const [prices, setPrices] = useState<FeePrice[]>([]);
  const [price, setPrice] = useState("");
  const [month, setMonth] = useState(currentPeriodStart().slice(0, 7));
  const [scope, setScope] = useState<"house" | "rooms">("house");
  const [picked, setPicked] = useState<number[]>([]);
  const [loadError, setLoadError] = useState("");
  const [errors, setErrors] = useState<Errors>({});
  const save = useSave();
  const roomCode = new Map(rooms.map((r) => [r.id, r.code]));
  const rentalRooms = rooms.filter((r) => r.type === "rental");

  const loadPrices = useCallback(async () => {
    try {
      setPrices(await listFeePrices(fee.id));
    } catch (err) {
      setLoadError(err instanceof ApiError ? err.message : "Không tải được lịch sử giá");
    }
  }, [fee.id]);
  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void loadPrices();
  }, [loadPrices]);

  const target = (p: FeePrice) => (p.room_id ? `Phòng ${roomCode.get(p.room_id) ?? p.room_id}` : "Chung cả nhà");
  const sorted = [...prices].sort((a, b) => b.effective_from.localeCompare(a.effective_from) || b.id - a.id);

  return (
    <div className={styles.group}>
      <p className={styles.groupTitle}>Đơn giá</p>
      <MoneyField label="Đơn giá mới (đồng)" required error={errors.price} value={price} onChange={setPrice} />
      <label className="field-label">
        <FieldLabel required>Áp dụng từ tháng</FieldLabel>
        <input
          className="input"
          type="month"
          aria-required
          aria-invalid={errors.month ? true : undefined}
          value={month}
          onChange={(e) => setMonth(e.target.value)}
        />
        <FieldError>{errors.month}</FieldError>
      </label>
      <p className="field-hint">Hóa đơn của các tháng trước giữ nguyên giá cũ.</p>
      <label className={styles.check}>
        <input type="radio" name={`scope-${fee.id}`} checked={scope === "house"} onChange={() => setScope("house")} />
        Cả nhà
      </label>
      <label className={styles.check}>
        <input type="radio" name={`scope-${fee.id}`} checked={scope === "rooms"} onChange={() => setScope("rooms")} />
        Chỉ một số phòng
      </label>
      {scope === "rooms" && (
        <div className={editStyles.roomGrid}>
          {rentalRooms.map((r) => (
            <label key={r.id} className={styles.check}>
              <input
                type="checkbox"
                checked={picked.includes(r.id)}
                onChange={(e) => setPicked(e.target.checked ? [...picked, r.id] : picked.filter((x) => x !== r.id))}
              />
              {r.code}
            </label>
          ))}
          <FieldError>{errors.rooms}</FieldError>
        </div>
      )}
      <button
        type="button"
        className="btn btn-primary"
        disabled={save.pending}
        onClick={async () => {
          const found = requireFields({ price, month }, { price: "đơn giá mới", month: "tháng áp dụng" });
          if (scope === "rooms" && picked.length === 0) found.rooms = "Chọn ít nhất một phòng";
          setErrors(found);
          if (Object.keys(found).length > 0) return focusFirstError();
          const ok = await save.run(() =>
            setFeePrice(fee.id, {
              unit_price: Number(price),
              effective_from: `${month}-01`,
              ...(scope === "rooms" ? { room_ids: picked } : {}),
            }),
          );
          if (ok) {
            setPrice("");
            await loadPrices();
            await onChanged();
          }
        }}
      >
        Lưu đơn giá
      </button>
      {save.error && (
        <p role="alert" className="alert-error">
          {save.error}
        </p>
      )}
      {save.done && <p className={editStyles.ok}>{save.done}</p>}

      <p className={styles.groupTitle}>Lịch sử giá</p>
      {loadError && (
        <p role="alert" className="alert-error">
          {loadError}
        </p>
      )}
      {sorted.length === 0 && !loadError && <p className="text-muted">Chưa có giá nào.</p>}
      {sorted.map((p) => (
        <div key={p.id} className={editStyles.historyRow}>
          <span>
            <strong>{formatVnd(p.unit_price)}</strong>
            <br />
            <span className="text-muted">
              {target(p)} · từ {monthOf(p.effective_from)}
            </span>
          </span>
          <button
            type="button"
            className={`btn ${styles.btnSecondary}`}
            aria-label={`Xóa giá ${formatVnd(p.unit_price)} từ ${monthOf(p.effective_from)}`}
            onClick={async () => {
              if (await save.run(() => deleteFeePrice(fee.id, p.id), "Đã xóa giá")) {
                await loadPrices();
                await onChanged();
              }
            }}
          >
            Xóa
          </button>
        </div>
      ))}
    </div>
  );
}

function RoomToggles({ fee, rooms }: { fee: FeeTemplate; rooms: Room[] }) {
  const [applies, setApplies] = useState<Record<number, boolean>>({});
  const [loadError, setLoadError] = useState("");
  const save = useSave();
  const rentalRooms = rooms.filter((r) => r.type === "rental");

  const load = useCallback(async () => {
    try {
      const rows = await getResolvedPrices(fee.id, currentPeriodStart());
      setApplies(Object.fromEntries(rows.map((r) => [r.room_id, r.applies])));
    } catch (err) {
      setLoadError(err instanceof ApiError ? err.message : "Không tải được danh sách phòng");
    }
  }, [fee.id]);
  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  return (
    <div className={styles.group}>
      <p className={styles.groupTitle}>Phòng có thu khoản này</p>
      <p className="text-muted">Bỏ chọn phòng không thu (ví dụ phòng không dùng wifi).</p>
      {loadError && (
        <p role="alert" className="alert-error">
          {loadError}
        </p>
      )}
      <div className={editStyles.roomGrid}>
        {rentalRooms.map((r) => (
          <label key={r.id} className={styles.check}>
            <input
              type="checkbox"
              disabled={save.pending || !(r.id in applies)}
              checked={applies[r.id] ?? false}
              onChange={async (e) => {
                const enabled = e.target.checked;
                if (await save.run(() => setRoomFee(fee.id, r.id, enabled), `Phòng ${r.code}: ${enabled ? "có thu" : "không thu"}`))
                  await load();
              }}
            />
            {r.code}
          </label>
        ))}
      </div>
      {save.error && (
        <p role="alert" className="alert-error">
          {save.error}
        </p>
      )}
      {save.done && <p className={editStyles.ok}>{save.done}</p>}
    </div>
  );
}

function FeeItem({ fee, rooms, onChanged }: { fee: FeeTemplate; rooms: Room[]; onChanged: () => Promise<void> }) {
  const [open, setOpen] = useState(false);
  const [name, setName] = useState(fee.name);
  const [prorate, setProrate] = useState(fee.prorate);
  const [nameError, setNameError] = useState("");
  const save = useSave();

  return (
    <div className={`${editStyles.item} ${fee.active ? "" : editStyles.itemOff}`}>
      <div className={editStyles.itemHead}>
        <div>
          <p className={editStyles.itemName}>{fee.name}</p>
          <p className="text-muted">
            {CALC_LABELS[fee.calc_method]}
            {fee.current_unit_price !== null && ` · ${formatVnd(fee.current_unit_price)}`}
            {fee.active ? "" : " · đang ngưng"}
          </p>
        </div>
        <button type="button" className={`btn ${styles.btnSecondary}`} onClick={() => setOpen(!open)}>
          {open ? "Đóng" : "Sửa"}
        </button>
      </div>
      {open && (
        <div className="stack">
          <label className="field-label">
            <FieldLabel required>Tên khoản phí</FieldLabel>
            <input
              className="input"
              aria-required
              aria-invalid={nameError ? true : undefined}
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
            <FieldError>{nameError}</FieldError>
          </label>
          <label className={styles.check}>
            <input type="checkbox" checked={prorate} onChange={(e) => setProrate(e.target.checked)} />
            Tính theo số ngày ở khi vào hoặc trả phòng giữa tháng
          </label>
          <button
            type="button"
            className="btn btn-primary"
            disabled={save.pending}
            onClick={async () => {
              setNameError(name.trim() ? "" : needed("tên khoản phí"));
              if (!name.trim()) return focusFirstError();
              if (await save.run(() => updateFee(fee.id, { name: name.trim(), prorate }))) await onChanged();
            }}
          >
            Lưu thay đổi
          </button>
          <button
            type="button"
            className={`btn ${styles.btnSecondary}`}
            disabled={save.pending}
            onClick={async () => {
              if (await save.run(() => updateFee(fee.id, { active: !fee.active }))) await onChanged();
            }}
          >
            {fee.active ? "Ngưng thu khoản này" : "Thu lại khoản này"}
          </button>
          {save.error && (
            <p role="alert" className="alert-error">
              {save.error}
            </p>
          )}
          {save.done && <p className={editStyles.ok}>{save.done}</p>}
          {!fee.is_rent && <RoomToggles fee={fee} rooms={rooms} />}
          {NO_PRICE.has(fee.calc_method) ? (
            <p className="text-muted">
              {fee.calc_method === "per_vehicle"
                ? "Giá giữ xe đặt ở mục Loại xe."
                : "Khoản này tính theo hóa đơn điện lực nên không có đơn giá."}
            </p>
          ) : (
            <PriceEditor fee={fee} rooms={rooms} onChanged={onChanged} />
          )}
        </div>
      )}
    </div>
  );
}

function CopyFees({ rooms, onChanged }: { rooms: Room[]; onChanged: () => Promise<void> }) {
  const rentalRooms = rooms.filter((r) => r.type === "rental");
  const [source, setSource] = useState("");
  const [targets, setTargets] = useState<number[]>([]);
  const [errors, setErrors] = useState<Errors>({});
  const save = useSave();
  if (rentalRooms.length < 2) return null;

  return (
    <div className={editStyles.item}>
      <p className={editStyles.itemName}>Sao chép phí từ phòng khác</p>
      <p className="text-muted">Chép các khoản bật/tắt và giá riêng của một phòng sang nhiều phòng cùng lúc.</p>
      <label className="field-label">
        <FieldLabel required>Phòng mẫu</FieldLabel>
        <select
          className={styles.select}
          aria-required
          aria-invalid={errors.source ? true : undefined}
          value={source}
          onChange={(e) => {
            setSource(e.target.value);
            setTargets(targets.filter((t) => String(t) !== e.target.value));
          }}
        >
          <option value="">Chọn phòng mẫu</option>
          {rentalRooms.map((r) => (
            <option key={r.id} value={r.id}>
              {r.code}
            </option>
          ))}
        </select>
        <FieldError>{errors.source}</FieldError>
      </label>
      <p className={styles.groupTitle}>
        <FieldLabel required>Chép sang các phòng</FieldLabel>
      </p>
      <div className={editStyles.roomGrid}>
        {rentalRooms
          .filter((r) => String(r.id) !== source)
          .map((r) => (
            <label key={r.id} className={styles.check}>
              <input
                type="checkbox"
                checked={targets.includes(r.id)}
                onChange={(e) => setTargets(e.target.checked ? [...targets, r.id] : targets.filter((x) => x !== r.id))}
              />
              {r.code}
            </label>
          ))}
      </div>
      <FieldError>{errors.targets}</FieldError>
      <button
        type="button"
        className="btn btn-primary"
        disabled={save.pending}
        onClick={async () => {
          const found: Errors = {};
          if (!source) found.source = "Chọn phòng mẫu";
          else if (targets.length === 0) found.targets = "Chọn ít nhất một phòng để chép sang";
          setErrors(found);
          if (Object.keys(found).length > 0) return focusFirstError();
          const n = targets.length;
          if (await save.run(() => copyFeesFromRoom(Number(source), targets), `Đã chép sang ${n} phòng`)) {
            setTargets([]);
            await onChanged();
          }
        }}
      >
        Sao chép
      </button>
      {save.error && (
        <p role="alert" className="alert-error">
          {save.error}
        </p>
      )}
      {save.done && <p className={editStyles.ok}>{save.done}</p>}
    </div>
  );
}

export function FeesEditor({ rooms }: { rooms: Room[] }) {
  const [fees, setFees] = useState<FeeTemplate[] | null>(null);
  const [error, setError] = useState("");
  const [version, setVersion] = useState(0); // đổi sau khi sao chép để các thẻ phí tải lại bật/tắt theo phòng

  const load = useCallback(async () => {
    try {
      setFees(await listAllFees());
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Không tải được bảng phí");
    }
  }, []);
  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  return (
    <section className="stack">
      {error && (
        <p role="alert" className="alert-error">
          {error}
        </p>
      )}
      {fees === null && !error && <p className="text-muted">Đang tải...</p>}
      {fees?.length === 0 && <p className="text-muted">Chưa có khoản phí nào. Thêm ở trình thiết lập nhà.</p>}
      {fees && fees.length > 0 && <CopyFees rooms={rooms} onChanged={async () => { await load(); setVersion((v) => v + 1); }} />}
      {fees?.map((f) => (
        <FeeItem key={`${f.id}-${version}`} fee={f} rooms={rooms} onChanged={load} />
      ))}
    </section>
  );
}
