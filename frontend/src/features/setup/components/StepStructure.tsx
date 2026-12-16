"use client";

// Bước 2: cấu trúc nhà. Nhập số dãy, số lầu, số phòng → app sinh tên, chủ nhà sửa được rồi lưu một lần (FR-SET-01, 02).
import { useEffect, useState } from "react";

import { FieldError, FieldLabel } from "@/components/FieldLabel";
import { ApiError } from "@/lib/api";
import { focusFirstError, needed } from "@/lib/validate";

import {
  bulkStructure,
  listRoomCategories,
  ROOM_TYPE_LABELS,
  updateRoom,
  type HouseTypePreset,
  type RoomCategory,
  type RoomType,
  type Structure,
} from "../api";
import styles from "../styles/Setup.module.css";
import { RoomCategoriesEditor } from "./RoomCategoriesEditor";

type DraftRoom = { code: string; type: RoomType };
type DraftFloor = { name: string; rooms: DraftRoom[] };
type DraftBuilding = { name: string; floors: DraftFloor[] };

const MAX_COUNT = 30;
const MAX_ROOMS = 200; // một lần tạo; nhà lớn hơn thì thêm phòng sau

function generate(type: HouseTypePreset, buildings: number, floors: number, rooms: number): DraftBuilding[] {
  let n = 0;
  return Array.from({ length: type.has_buildings ? buildings : 1 }, (_, b) => ({
    name: `Dãy ${String.fromCharCode(65 + b)}`,
    floors: Array.from({ length: type.has_floors ? floors : 1 }, (_, f) => ({
      name: `Lầu ${f + 1}`,
      rooms: Array.from({ length: rooms }, () => ({ code: `P${++n}`, type: "rental" as RoomType })),
    })),
  }));
}

type Props = {
  houseType: HouseTypePreset;
  structure: Structure;
  onSaved: () => Promise<void>;
  onBack: () => void;
  onNext: () => void;
};

export function StepStructure({ houseType, structure, onSaved, onBack, onNext }: Props) {
  const hasRooms = structure.rooms.length > 0;
  const [counts, setCounts] = useState({ buildings: "1", floors: "3", rooms: "4" });
  const [draft, setDraft] = useState<DraftBuilding[] | null>(null);
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);
  const [countErrors, setCountErrors] = useState<Record<string, string>>({});
  const [tried, setTried] = useState(false);
  const [categories, setCategories] = useState<RoomCategory[]>([]);
  // Chọn lầu trước rồi mới hiện phòng của lầu đó, để danh sách không quá dài.
  const floorTabs = [
    ...structure.floors.map((f) => {
      const building = structure.buildings.find((b) => b.id === f.building_id);
      const label = structure.buildings.length > 1 && building ? `${building.name} – ${f.name}` : f.name;
      return { key: String(f.id), label, rooms: structure.rooms.filter((r) => r.floor_id === f.id) };
    }),
    {
      key: "none",
      label: "Chưa xếp lầu",
      rooms: structure.rooms.filter((r) => r.floor_id === null || !structure.floors.some((f) => f.id === r.floor_id)),
    },
  ].filter((t) => t.rooms.length > 0);
  const [floorKey, setFloorKey] = useState<string | null>(null);
  const currentTab = floorTabs.find((t) => t.key === floorKey) ?? floorTabs[0];
  const shownRooms = floorTabs.length > 1 ? (currentTab?.rooms ?? []) : structure.rooms;
  const loadCategories = () => listRoomCategories().then(setCategories);
  useEffect(() => {
    listRoomCategories()
      .then(setCategories)
      .catch(() => setCategories([]));
  }, []);

  const num = (v: string) => Math.min(MAX_COUNT, Math.max(1, Number(v) || 1));

  function patchRoom(b: number, f: number, r: number, change: Partial<DraftRoom>) {
    setDraft((d) =>
      d!.map((bld, bi) =>
        bi !== b
          ? bld
          : {
              ...bld,
              floors: bld.floors.map((fl, fi) =>
                fi !== f ? fl : { ...fl, rooms: fl.rooms.map((rm, ri) => (ri !== r ? rm : { ...rm, ...change })) },
              ),
            },
      ),
    );
  }

  function makeDraft() {
    const found: Record<string, string> = {};
    if (houseType.has_buildings && !Number(counts.buildings)) found.buildings = needed("số dãy");
    if (houseType.has_floors && !Number(counts.floors)) found.floors = needed("số lầu");
    if (!Number(counts.rooms)) found.rooms = needed("số phòng");
    setCountErrors(found);
    if (Object.keys(found).length > 0) {
      setError("");
      return focusFirstError();
    }
    setTried(false);
    const b = houseType.has_buildings ? num(counts.buildings) : 1;
    const f = houseType.has_floors ? num(counts.floors) : 1;
    const total = b * f * num(counts.rooms);
    if (total > MAX_ROOMS) return setError(`Một lần chỉ tạo tối đa ${MAX_ROOMS} phòng (đang là ${total}). Hãy giảm số lượng.`);
    setError("");
    setDraft(generate(houseType, b, f, num(counts.rooms)));
  }

  async function save() {
    if (!draft) return setError("Hãy bấm Tạo danh sách phòng trước");
    const codes = draft.flatMap((b) => b.floors.flatMap((f) => f.rooms.map((r) => r.code.trim())));
    if (codes.some((c) => !c)) {
      setTried(true);
      setError("Có phòng chưa có tên, hãy nhập tên cho các ô màu đỏ");
      return focusFirstError();
    }
    if (new Set(codes).size !== codes.length) return setError("Có tên phòng bị trùng");
    setPending(true);
    setError("");
    try {
      await bulkStructure({
        buildings: draft.map((b) => ({
          name: houseType.has_buildings ? b.name.trim() : null,
          floors: b.floors.map((f) => ({
            name: houseType.has_floors ? f.name.trim() : null,
            rooms: f.rooms.map((r) => ({ code: r.code.trim(), type: r.type })),
          })),
        })),
      });
      await onSaved();
      onNext();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Không lưu được, vui lòng thử lại");
    } finally {
      setPending(false);
    }
  }

  async function changeExisting(id: number, change: { code?: string; type?: RoomType; category_id?: number | null }) {
    setError("");
    try {
      await updateRoom(id, change);
      await onSaved();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Không lưu được, vui lòng thử lại");
    }
  }

  return (
    <section className="stack">
      <h2 className="page-title">Cấu trúc nhà</h2>
      {!hasRooms && (
        <p className="form-legend">
          Ô có dấu <span className="req">*</span> là bắt buộc. Tên phòng, tên dãy, tên lầu có thể sửa sau.
        </p>
      )}
      {hasRooms ? (
        <>
          <RoomCategoriesEditor categories={categories} onChanged={loadCategories} />
          <p className="text-muted">
            Nhà đã có {structure.rooms.length} phòng. Bạn có thể sửa tên phòng (vd theo tên người ở), cách dùng và loại
            phòng.
          </p>
          {floorTabs.length > 1 && (
            <div className={styles.floorTabs} role="group" aria-label="Chọn lầu">
              {floorTabs.map((t) => (
                <button
                  key={t.key}
                  type="button"
                  aria-pressed={t.key === currentTab?.key}
                  className={`btn ${t.key === currentTab?.key ? "btn-primary" : styles.btnSecondary}`}
                  onClick={() => setFloorKey(t.key)}
                >
                  {t.label} ({t.rooms.length} phòng)
                </button>
              ))}
            </div>
          )}
          {shownRooms.map((r) => (
            <div key={r.id} className={categories.length > 0 ? styles.roomRow : styles.rowWide}>
              <input
                className="input"
                aria-label={`Tên phòng ${r.code}`}
                defaultValue={r.code}
                onBlur={(e) =>
                  e.target.value.trim() !== r.code && changeExisting(r.id, { code: e.target.value.trim() })
                }
              />
              <select
                className={styles.select}
                aria-label={`Phòng ${r.code} dùng để`}
                value={r.type}
                onChange={(e) => changeExisting(r.id, { type: e.target.value as RoomType })}
              >
                {Object.entries(ROOM_TYPE_LABELS).map(([k, label]) => (
                  <option key={k} value={k}>
                    {label}
                  </option>
                ))}
              </select>
              {categories.length > 0 && (
                <select
                  className={styles.select}
                  aria-label={`Loại phòng ${r.code}`}
                  value={r.category_id ?? ""}
                  onChange={(e) =>
                    changeExisting(r.id, { category_id: e.target.value === "" ? null : Number(e.target.value) })
                  }
                >
                  <option value="">Chưa chọn loại</option>
                  {categories.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.name}
                    </option>
                  ))}
                </select>
              )}
            </div>
          ))}
        </>
      ) : (
        <>
          <div className={styles.row}>
            {houseType.has_buildings && (
              <label className="field">
                <span className="field-label">
                  <FieldLabel required>Số dãy</FieldLabel>
                </span>
                <input
                  className="input"
                  aria-required
                  aria-invalid={countErrors.buildings ? true : undefined}
                  inputMode="numeric"
                  value={counts.buildings}
                  onChange={(e) => setCounts({ ...counts, buildings: e.target.value.replace(/\D/g, "") })}
                />
                <FieldError>{countErrors.buildings}</FieldError>
              </label>
            )}
            {houseType.has_floors && (
              <label className="field">
                <span className="field-label">
                  <FieldLabel required>Số lầu{houseType.has_buildings ? " mỗi dãy" : ""}</FieldLabel>
                </span>
                <input
                  className="input"
                  aria-required
                  aria-invalid={countErrors.floors ? true : undefined}
                  inputMode="numeric"
                  value={counts.floors}
                  onChange={(e) => setCounts({ ...counts, floors: e.target.value.replace(/\D/g, "") })}
                />
                <FieldError>{countErrors.floors}</FieldError>
              </label>
            )}
            <label className="field">
              <span className="field-label">
                <FieldLabel required>
                  Số phòng{houseType.has_floors ? " mỗi lầu" : houseType.has_buildings ? " mỗi dãy" : ""}
                </FieldLabel>
              </span>
              <input
                className="input"
                aria-required
                aria-invalid={countErrors.rooms ? true : undefined}
                inputMode="numeric"
                value={counts.rooms}
                onChange={(e) => setCounts({ ...counts, rooms: e.target.value.replace(/\D/g, "") })}
              />
              <FieldError>{countErrors.rooms}</FieldError>
            </label>
          </div>
          <button
            type="button"
            className={`btn ${styles.btnSecondary}`}
            onClick={makeDraft}
          >
            {draft ? "Tạo lại danh sách" : "Tạo danh sách phòng"}
          </button>
          {draft?.map((b, bi) => (
            <div key={bi} className={styles.group}>
              {houseType.has_buildings && (
                <input
                  className="input"
                  aria-label="Tên dãy"
                  value={b.name}
                  onChange={(e) => setDraft(draft.map((x, i) => (i === bi ? { ...x, name: e.target.value } : x)))}
                />
              )}
              {b.floors.map((f, fi) => (
                <div key={fi} className="stack" style={{ gap: "0.5rem" }}>
                  {houseType.has_floors && (
                    <input
                      className="input"
                      aria-label="Tên lầu"
                      value={f.name}
                      onChange={(e) =>
                        setDraft(
                          draft.map((x, i) =>
                            i !== bi
                              ? x
                              : {
                                  ...x,
                                  floors: x.floors.map((y, j) => (j === fi ? { ...y, name: e.target.value } : y)),
                                },
                          ),
                        )
                      }
                    />
                  )}
                  {f.rooms.map((r, ri) => (
                    <div key={ri} className={styles.rowWide}>
                      <input
                        className="input"
                        aria-label="Tên phòng"
                        aria-invalid={tried && !r.code.trim() ? true : undefined}
                        value={r.code}
                        onChange={(e) => patchRoom(bi, fi, ri, { code: e.target.value })}
                      />
                      <select
                        className={styles.select}
                        aria-label="Loại phòng"
                        value={r.type}
                        onChange={(e) => patchRoom(bi, fi, ri, { type: e.target.value as RoomType })}
                      >
                        {Object.entries(ROOM_TYPE_LABELS).map(([k, label]) => (
                          <option key={k} value={k}>
                            {label}
                          </option>
                        ))}
                      </select>
                    </div>
                  ))}
                </div>
              ))}
            </div>
          ))}
        </>
      )}
      {error && (
        <p role="alert" className="alert-error">
          {error}
        </p>
      )}
      <div className={styles.nav}>
        <button type="button" className={`btn ${styles.btnSecondary}`} onClick={onBack}>
          Quay lại
        </button>
        {hasRooms ? (
          <button type="button" className="btn btn-primary" onClick={onNext}>
            Tiếp tục
          </button>
        ) : (
          <button type="button" className="btn btn-primary" disabled={pending} onClick={save}>
            {pending ? "Đang lưu..." : "Lưu và tiếp tục"}
          </button>
        )}
      </div>
    </section>
  );
}
