"use client";

// Loại phòng của nhà (vd Phòng lớn tối đa 5 người, Phòng nhỏ 2 người): để chọn sổ xuống cho từng phòng.
// Số người tối đa chặn khi nhận người thuê; giá gợi ý điền sẵn giá tiền phòng ở bước Bảng phí.
import { useState } from "react";

import { FieldError, FieldLabel } from "@/components/FieldLabel";
import { ApiError } from "@/lib/api";
import { formatVnd } from "@/lib/money";

import {
  createRoomCategory,
  deleteRoomCategory,
  updateRoomCategory,
  type RoomCategory,
  type RoomCategoryInput,
} from "../api";
import styles from "../styles/Setup.module.css";

type Props = { categories: RoomCategory[]; onChanged: () => Promise<void> };

const toNum = (v: string): number | null => (v === "" ? null : Number(v));
const digits = (v: string) => v.replace(/\D/g, "");

export function RoomCategoriesEditor({ categories, onChanged }: Props) {
  const [draft, setDraft] = useState({ name: "", max_people: "", suggested_rent: "" });
  const [nameError, setNameError] = useState("");
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);

  async function run(action: () => Promise<unknown>) {
    setPending(true);
    setError("");
    try {
      await action();
      await onChanged();
      return true;
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Không lưu được, vui lòng thử lại");
      return false;
    } finally {
      setPending(false);
    }
  }

  const change = (id: number, data: RoomCategoryInput) => run(() => updateRoomCategory(id, data));

  async function add() {
    if (!draft.name.trim()) {
      setNameError("Nhập tên loại phòng, ví dụ Phòng lớn");
      return;
    }
    setNameError("");
    const ok = await run(() =>
      createRoomCategory({
        name: draft.name.trim(),
        max_people: toNum(draft.max_people),
        suggested_rent: toNum(draft.suggested_rent),
      }),
    );
    if (ok) setDraft({ name: "", max_people: "", suggested_rent: "" });
  }

  return (
    <div className={styles.group}>
      <p className={styles.groupTitle}>Loại phòng</p>
      <p className="text-muted">
        Ví dụ: Phòng lớn tối đa 5 người, Phòng nhỏ 2 người, Phòng ban công 2 người. Giá gợi ý sẽ điền sẵn ở bước Bảng
        phí, phòng nào khác giá thì sửa riêng.
      </p>
      {categories.map((c) => (
        <div key={c.id} className={styles.roomRow}>
          <label className="field-label">
            Tên loại
            <input
              className="input"
              defaultValue={c.name}
              maxLength={50}
              onBlur={(e) =>
                e.target.value.trim() &&
                e.target.value.trim() !== c.name &&
                change(c.id, { name: e.target.value.trim() })
              }
            />
          </label>
          <label className="field-label">
            Tối đa (người)
            <input
              className="input"
              inputMode="numeric"
              defaultValue={c.max_people ?? ""}
              onChange={(e) => (e.target.value = digits(e.target.value))}
              onBlur={(e) =>
                toNum(e.target.value) !== c.max_people && change(c.id, { max_people: toNum(e.target.value) })
              }
            />
          </label>
          <label className="field-label">
            Giá gợi ý (đồng)
            <input
              className="input"
              inputMode="numeric"
              defaultValue={c.suggested_rent ?? ""}
              onChange={(e) => (e.target.value = digits(e.target.value))}
              onBlur={(e) =>
                toNum(e.target.value) !== c.suggested_rent && change(c.id, { suggested_rent: toNum(e.target.value) })
              }
            />
            {c.suggested_rent !== null && <span className="field-hint">{formatVnd(c.suggested_rent)}</span>}
          </label>
          <button
            type="button"
            className={`btn ${styles.btnSecondary}`}
            disabled={pending}
            aria-label={`Xóa loại ${c.name}`}
            onClick={() => run(() => deleteRoomCategory(c.id))}
          >
            Xóa {c.name}
          </button>
        </div>
      ))}

      <div className="field">
        <label className="field-label">
          <FieldLabel required>Tên loại phòng mới</FieldLabel>
          <input
            className="input"
            value={draft.name}
            maxLength={50}
            aria-invalid={nameError ? true : undefined}
            onChange={(e) => setDraft({ ...draft, name: e.target.value })}
          />
        </label>
        <FieldError>{nameError}</FieldError>
      </div>
      <div className={styles.roomRow}>
        <label className="field-label">
          <FieldLabel optional>Số người tối đa</FieldLabel>
          <input
            className="input"
            inputMode="numeric"
            value={draft.max_people}
            onChange={(e) => setDraft({ ...draft, max_people: digits(e.target.value) })}
          />
        </label>
        <label className="field-label">
          <FieldLabel optional>Giá gợi ý (đồng)</FieldLabel>
          <input
            className="input"
            inputMode="numeric"
            value={draft.suggested_rent}
            onChange={(e) => setDraft({ ...draft, suggested_rent: digits(e.target.value) })}
          />
        </label>
      </div>
      <button type="button" className="btn btn-primary" disabled={pending} onClick={add}>
        Thêm loại phòng
      </button>
      {error && (
        <p role="alert" className="alert-error">
          {error}
        </p>
      )}
    </div>
  );
}
