"use client";

// Bước 2: cấu trúc nhà. Nhập số dãy, số lầu, số phòng → app sinh tên, chủ nhà sửa được rồi lưu một lần (FR-SET-01, 02).
import { useState } from "react";

import { ApiError } from "@/lib/api";

import {
  bulkStructure,
  ROOM_TYPE_LABELS,
  updateRoom,
  type HouseTypePreset,
  type RoomType,
  type Structure,
} from "../api";
import styles from "../styles/Setup.module.css";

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
    const b = houseType.has_buildings ? num(counts.buildings) : 1;
    const f = houseType.has_floors ? num(counts.floors) : 1;
    const total = b * f * num(counts.rooms);
    if (total > MAX_ROOMS) return setError(`Một lần chỉ tạo tối đa ${MAX_ROOMS} phòng (đang là ${total}). Hãy giảm số lượng.`);
    setError("");
    setDraft(generate(houseType, b, f, num(counts.rooms)));
  }

  async function save() {
    if (!draft) return;
    const codes = draft.flatMap((b) => b.floors.flatMap((f) => f.rooms.map((r) => r.code.trim())));
    if (codes.some((c) => !c)) return setError("Có phòng chưa có tên");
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

  async function changeExisting(id: number, change: { code?: string; type?: RoomType }) {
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
      {hasRooms ? (
        <>
          <p className="text-muted">Nhà đã có {structure.rooms.length} phòng. Bạn có thể sửa tên và loại phòng.</p>
          {structure.rooms.map((r) => (
            <div key={r.id} className={styles.rowWide}>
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
                aria-label={`Loại phòng ${r.code}`}
                value={r.type}
                onChange={(e) => changeExisting(r.id, { type: e.target.value as RoomType })}
              >
                {Object.entries(ROOM_TYPE_LABELS).map(([k, label]) => (
                  <option key={k} value={k}>
                    {label}
                  </option>
                ))}
              </select>
            </div>
          ))}
        </>
      ) : (
        <>
          <div className={styles.row}>
            {houseType.has_buildings && (
              <label className="field">
                <span className="field-label">Số dãy</span>
                <input
                  className="input"
                  inputMode="numeric"
                  value={counts.buildings}
                  onChange={(e) => setCounts({ ...counts, buildings: e.target.value.replace(/\D/g, "") })}
                />
              </label>
            )}
            {houseType.has_floors && (
              <label className="field">
                <span className="field-label">Số lầu{houseType.has_buildings ? " mỗi dãy" : ""}</span>
                <input
                  className="input"
                  inputMode="numeric"
                  value={counts.floors}
                  onChange={(e) => setCounts({ ...counts, floors: e.target.value.replace(/\D/g, "") })}
                />
              </label>
            )}
            <label className="field">
              <span className="field-label">
                Số phòng{houseType.has_floors ? " mỗi lầu" : houseType.has_buildings ? " mỗi dãy" : ""}
              </span>
              <input
                className="input"
                inputMode="numeric"
                value={counts.rooms}
                onChange={(e) => setCounts({ ...counts, rooms: e.target.value.replace(/\D/g, "") })}
              />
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
          <button type="button" className="btn btn-primary" disabled={!draft || pending} onClick={save}>
            {pending ? "Đang lưu..." : "Lưu và tiếp tục"}
          </button>
        )}
      </div>
    </section>
  );
}
