"use client";

// Danh sách phòng theo lầu và trạng thái; bấm một phòng để nhận người thuê hoặc sửa thông tin (FR-ROOM-01, 02).
import { useCallback, useEffect, useState } from "react";

import { ApiError } from "@/lib/api";
import {
  getStructure,
  listVehicleTypes,
  ROOM_TYPE_LABELS,
  type Room,
  type Structure,
  type VehicleType,
} from "@/features/setup/api";

import { listTenancies, type Tenancy } from "../api";
import styles from "../styles/Tenancy.module.css";
import { CheckInForm } from "./CheckInForm";
import { MoveInReadings } from "./MoveInReadings";
import { MoveOutPanel } from "./MoveOutPanel";
import { TenantEditor } from "./TenantEditor";

export function RoomList() {
  const [structure, setStructure] = useState<Structure | null>(null);
  const [tenancies, setTenancies] = useState<Tenancy[]>([]);
  const [types, setTypes] = useState<VehicleType[]>([]);
  const [open, setOpen] = useState<number | null>(null);
  const [error, setError] = useState("");
  const [meterWarning, setMeterWarning] = useState<{ tenancyId: number; text: string; typed: Record<number, string> } | null>(
    null,
  );
  const [pickedFloor, setPickedFloor] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      const [s, t, v] = await Promise.all([getStructure(), listTenancies(), listVehicleTypes()]);
      setStructure(s);
      setTenancies(t);
      setTypes(v);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Không tải được danh sách phòng");
    }
  }, []);
  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  const replaceTenancy = (t: Tenancy) => setTenancies((list) => [...list.filter((x) => x.id !== t.id), t]);
  const removeTenancy = (t: Tenancy) => {
    setTenancies((list) => list.filter((x) => x.id !== t.id));
    setOpen(null);
  };

  if (error) {
    return (
      <p role="alert" className="alert-error">
        {error}
      </p>
    );
  }
  if (!structure) return <p className="text-muted">Đang tải...</p>;
  if (structure.rooms.length === 0) {
    return <p className="text-muted">Chưa có phòng nào. Hãy thiết lập nhà trước.</p>;
  }

  const byRoom = new Map(tenancies.map((t) => [t.room_id, t]));
  const groups: { title: string; rooms: Room[] }[] = [];
  for (const floor of structure.floors) {
    const rooms = structure.rooms.filter((r) => r.floor_id === floor.id);
    if (rooms.length) groups.push({ title: floor.name, rooms });
  }
  const loose = structure.rooms.filter(
    (r) => r.floor_id === null || !structure.floors.some((f) => f.id === r.floor_id),
  );
  if (loose.length)
    groups.push({
      title: groups.length ? "Các phòng khác" : "Các phòng",
      rooms: loose,
    });

  // Chọn lầu trước rồi mới hiện phòng của lầu đó, để danh sách không quá dài.
  const current = groups.find((g) => g.title === pickedFloor) ?? groups[0];
  const shown = groups.length > 1 ? [current] : groups;

  return (
    <div className="stack">
      {groups.length > 1 && (
        <div className={styles.floorTabs} role="group" aria-label="Chọn lầu">
          {groups.map((g) => (
            <button
              key={g.title}
              type="button"
              aria-pressed={g.title === current.title}
              className={`btn ${g.title === current.title ? "btn-primary" : styles.secondary}`}
              onClick={() => {
                setPickedFloor(g.title);
                setOpen(null);
              }}
            >
              {g.title} ({g.rooms.length} phòng)
            </button>
          ))}
        </div>
      )}
      {shown.map((g) => (
        <section key={g.title} className={styles.floor}>
          <h2 className={styles.floorTitle}>{g.title}</h2>
          {g.rooms.map((room) => {
            const tenancy = byRoom.get(room.id);
            const rentable = room.type === "rental";
            return (
              <div key={room.id} className={styles.room}>
                <div className={styles.roomHead}>
                  <div>
                    <p className={styles.roomCode}>Phòng {room.code}</p>
                    <p className="text-muted">{tenancy ? tenancy.display_name : ROOM_TYPE_LABELS[room.type]}</p>
                  </div>
                  <span className={`${styles.badge} ${tenancy || !rentable ? "" : styles.badgeFree}`}>
                    {tenancy ? "Đang thuê" : rentable ? "Trống" : ROOM_TYPE_LABELS[room.type]}
                  </span>
                </div>
                {rentable && (
                  <button
                    type="button"
                    className={`btn ${tenancy ? styles.secondary : "btn-primary"}`}
                    aria-expanded={open === room.id}
                    onClick={() => setOpen(open === room.id ? null : room.id)}
                  >
                    {open === room.id ? "Đóng" : tenancy ? "Xem và sửa" : "Nhận người thuê"}
                  </button>
                )}
                {open === room.id && rentable && !tenancy && (
                  <CheckInForm
                    room={room}
                    types={types}
                    onDone={async (t, failed) => {
                      // Giữ phòng đang mở để thấy (và sửa được) số đồng hồ lúc nhận.
                      replaceTenancy(t);
                      setMeterWarning(failed ? { tenancyId: t.id, ...failed } : null);
                    }}
                  />
                )}
                {open === room.id && tenancy && (
                  <>
                    <MoveInReadings
                      key={`so-${tenancy.id}`}
                      tenancyId={tenancy.id}
                      startDate={tenancy.start_date}
                      failed={meterWarning?.tenancyId === tenancy.id ? meterWarning : undefined}
                    />
                    <TenantEditor key={tenancy.id} tenancy={tenancy} types={types} onChanged={replaceTenancy} />
                    <MoveOutPanel
                      key={`tra-${tenancy.id}`}
                      tenancy={tenancy}
                      onNoticed={replaceTenancy}
                      onMovedOut={removeTenancy}
                    />
                  </>
                )}
              </div>
            );
          })}
        </section>
      ))}
    </div>
  );
}
