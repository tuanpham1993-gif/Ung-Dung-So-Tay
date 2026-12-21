"use client";

// Phòng và người thuê (FR-ROOM-01, 02, ảnh 02-Phong): bảng phòng bên trái, khung chi tiết bên phải.
// Điện thoại: bảng cuộn ngang, khung chi tiết nằm dưới bảng. Chọn một phòng để nhận người, sửa thông tin hoặc trả phòng.
import Link from "next/link";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";

import {
  currentPeriodStart,
  getResolvedPrices,
  getStructure,
  listFees,
  listVehicleTypes,
  ROOM_TYPE_LABELS,
  type Room,
  type Structure,
  type VehicleType,
} from "@/features/setup/api";
import { ApiError } from "@/lib/api";
import { formatVnd } from "@/lib/money";

import { listTenancies, type Tenancy } from "../api";
import styles from "../styles/Tenancy.module.css";
import { CheckInForm } from "./CheckInForm";
import { MoveInReadings } from "./MoveInReadings";
import { MoveOutPanel } from "./MoveOutPanel";
import { TenantEditor } from "./TenantEditor";

type Filter = "all" | "renting" | "family" | "leaving" | "empty";
type Status = { key: "renting" | "leaving" | "family" | "empty" | "other"; label: string };

const vnDate = (iso: string) => iso.split("-").reverse().join("/");

/** Số tháng tròn từ ngày vào ở đến hôm nay (tháng lịch từ ngày vào, BR-20). */
function monthsSince(startIso: string, now = new Date()): number {
  const [y, m, d] = startIso.split("-").map(Number);
  const months = (now.getFullYear() - y) * 12 + (now.getMonth() + 1 - m);
  return Math.max(0, now.getDate() < d ? months - 1 : months);
}

function statusOf(room: Room, tenancy: Tenancy | undefined): Status {
  if (room.type === "family") return { key: "family", label: "Người nhà" };
  if (room.type !== "rental") return { key: "other", label: ROOM_TYPE_LABELS[room.type] };
  if (!tenancy) return { key: "empty", label: "Phòng trống" };
  if (tenancy.notice_date) return { key: "leaving", label: `Báo trả ${vnDate(tenancy.notice_date).slice(0, 5)}` };
  return { key: "renting", label: "Đang thuê" };
}

export function RoomList() {
  const [structure, setStructure] = useState<Structure | null>(null);
  const [tenancies, setTenancies] = useState<Tenancy[]>([]);
  const [types, setTypes] = useState<VehicleType[]>([]);
  const [rents, setRents] = useState<Record<number, number>>({});
  const [selected, setSelected] = useState<number | null>(null);
  const [filter, setFilter] = useState<Filter>("all");
  const [query, setQuery] = useState("");
  const [error, setError] = useState("");
  const [meterWarning, setMeterWarning] = useState<{
    tenancyId: number;
    text: string;
    typed: Record<number, string>;
  } | null>(null);
  const panelRef = useRef<HTMLElement>(null);

  const load = useCallback(async () => {
    try {
      const [s, t, v] = await Promise.all([getStructure(), listTenancies(), listVehicleTypes()]);
      setStructure(s);
      setTenancies(t);
      setTypes(v);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Không tải được danh sách phòng");
    }
    // Giá phòng chỉ để hiện thêm; không đọc được thì bỏ trống cột, không báo lỗi cả trang.
    try {
      const rent = (await listFees()).find((fee) => fee.is_rent);
      if (rent) {
        const rows = await getResolvedPrices(rent.id, currentPeriodStart());
        setRents(Object.fromEntries(rows.filter((r) => r.unit_price !== null).map((r) => [r.room_id, r.unit_price!])));
      }
    } catch {
      setRents({});
    }
  }, []);
  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  const replaceTenancy = (t: Tenancy) => setTenancies((list) => [...list.filter((x) => x.id !== t.id), t]);
  const removeTenancy = (t: Tenancy) => setTenancies((list) => list.filter((x) => x.id !== t.id));

  const byRoom = useMemo(() => new Map(tenancies.map((t) => [t.room_id, t])), [tenancies]);
  const rows = useMemo(() => {
    if (!structure) return [];
    const floorName = new Map(structure.floors.map((f) => [f.id, f.name]));
    const floorOrder = new Map(structure.floors.map((f, i) => [f.id, i]));
    return [...structure.rooms]
      .sort(
        (a, b) =>
          (floorOrder.get(a.floor_id ?? -1) ?? 999) - (floorOrder.get(b.floor_id ?? -1) ?? 999) ||
          a.code.localeCompare(b.code, "vi", { numeric: true }),
      )
      .map((room) => {
        const tenancy = byRoom.get(room.id);
        return { room, tenancy, status: statusOf(room, tenancy), floor: floorName.get(room.floor_id ?? -1) ?? "" };
      });
  }, [structure, byRoom]);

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

  const count = (f: Filter) =>
    rows.filter((r) =>
      f === "all"
        ? true
        : f === "renting"
          ? r.tenancy !== undefined
          : f === "family"
            ? r.status.key === "family"
            : f === "leaving"
              ? r.status.key === "leaving"
              : r.status.key === "empty",
    ).length;
  const q = query.trim().toLowerCase();
  const shown = rows.filter((r) => {
    const inFilter =
      filter === "all" ||
      (filter === "renting" && r.tenancy !== undefined) ||
      (filter === "family" && r.status.key === "family") ||
      (filter === "leaving" && r.status.key === "leaving") ||
      (filter === "empty" && r.status.key === "empty");
    const text = `${r.room.code} ${r.tenancy?.display_name ?? ""} ${r.tenancy?.phone ?? ""}`.toLowerCase();
    return inFilter && (q === "" || text.includes(q));
  });
  const current = rows.find((r) => r.room.id === selected) ?? null;
  const filters: { key: Filter; label: string }[] = [
    { key: "all", label: "Tất cả" },
    { key: "renting", label: "Đang thuê" },
    { key: "family", label: "Người nhà" },
    { key: "leaving", label: "Sắp trả phòng" },
    { key: "empty", label: "Phòng trống" },
  ];

  function choose(id: number) {
    setSelected(id);
    // Điện thoại: khung chi tiết nằm dưới bảng, cuộn tới cho thấy.
    requestAnimationFrame(() => panelRef.current?.scrollIntoView({ block: "nearest", behavior: "smooth" }));
  }

  return (
    <div className="stack">
      <p className="text-muted">
        {rows.length} phòng · {count("renting")} đang có người · {count("empty")} phòng trống
      </p>
      <div className={styles.toolbar}>
        <div className={styles.chips} role="group" aria-label="Lọc phòng">
          {filters.map((f) => (
            <button
              key={f.key}
              type="button"
              aria-pressed={filter === f.key}
              className={`${styles.chip} ${filter === f.key ? styles.chipOn : ""}`}
              onClick={() => setFilter(f.key)}
            >
              {f.label} {count(f.key)}
            </button>
          ))}
        </div>
        <label className={styles.search}>
          <span className={styles.srOnly}>Tìm phòng, số điện thoại, tên</span>
          <input
            className="input"
            type="search"
            placeholder="Tìm phòng, số điện thoại, tên"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </label>
      </div>
      <p className="text-muted">
        Hiện {shown.length} / {rows.length} phòng
      </p>

      <div className={styles.columns}>
        <div className={styles.tableWrap}>
          <table className={styles.table}>
            <thead>
              <tr>
                <th scope="col">Phòng</th>
                <th scope="col">Người thuê</th>
                <th scope="col">Điện thoại</th>
                <th scope="col" className={styles.money}>
                  Giá phòng
                </th>
                <th scope="col">Tình trạng</th>
                <th scope="col">Thao tác</th>
              </tr>
            </thead>
            <tbody>
              {shown.map(({ room, tenancy, status, floor }) => (
                <tr
                  key={room.id}
                  className={room.id === selected ? styles.rowOn : undefined}
                  onClick={() => choose(room.id)}
                >
                  <th scope="row">
                    <span className={styles.roomLink}>{room.code}</span>
                    {floor && <span className={styles.sub}>{floor}</span>}
                  </th>
                  <td className={styles.strongCell}>{tenancy?.display_name ?? "—"}</td>
                  <td>{tenancy?.phone ?? "—"}</td>
                  <td className={styles.money}>{rents[room.id] !== undefined ? formatVnd(rents[room.id]) : "—"}</td>
                  <td>
                    <span className={`${styles.pill} ${styles[status.key]}`}>{status.label}</span>
                  </td>
                  <td>
                    {(tenancy || status.key === "empty") && (
                      <button
                        type="button"
                        className={`btn ${tenancy ? styles.secondary : "btn-primary"}`}
                        aria-pressed={room.id === selected}
                        onClick={(e) => {
                          e.stopPropagation();
                          choose(room.id);
                        }}
                      >
                        {tenancy ? "Xem và sửa" : "Nhận người"}
                      </button>
                    )}
                  </td>
                </tr>
              ))}
              {shown.length === 0 && (
                <tr>
                  <td colSpan={6} className="text-muted">
                    Không có phòng nào khớp.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        <aside className={styles.detail} ref={panelRef} aria-label="Chi tiết phòng">
          {!current && <p className="text-muted">Chọn một phòng ở bảng để nhận người, sửa thông tin hoặc trả phòng.</p>}
          {current && (
            <div className={styles.room}>
              <div className={styles.roomHead}>
                <h2 className={styles.roomCode}>Phòng {current.room.code}</h2>
                <span className={`${styles.pill} ${styles[current.status.key]}`}>{current.status.label}</span>
              </div>

              {current.tenancy ? (
                <>
                  <div className={styles.facts}>
                    <p>
                      <span>Người thuê</span>
                      <strong>
                        {current.tenancy.display_name}
                        {current.tenancy.phone ? ` · ${current.tenancy.phone}` : ""}
                      </strong>
                    </p>
                    <p>
                      <span>Số người ở</span>
                      <strong>{current.tenancy.people_count}</strong>
                    </p>
                    <p>
                      <span>Vào ở từ</span>
                      <strong>{vnDate(current.tenancy.start_date)}</strong>
                    </p>
                    <p>
                      <span>Đã ở</span>
                      <strong>{monthsSince(current.tenancy.start_date)} tháng</strong>
                    </p>
                    <p>
                      <span>Tiền cọc</span>
                      <strong>{formatVnd(current.tenancy.deposit)}</strong>
                    </p>
                    {rents[current.room.id] !== undefined && (
                      <p>
                        <span>Giá phòng</span>
                        <strong>{formatVnd(rents[current.room.id])}</strong>
                      </p>
                    )}
                  </div>
                  <Link href="/chu-nha/hoa-don" className="btn">
                    Xem hóa đơn
                  </Link>
                  <MoveInReadings
                    key={`so-${current.tenancy.id}`}
                    tenancyId={current.tenancy.id}
                    startDate={current.tenancy.start_date}
                    failed={meterWarning?.tenancyId === current.tenancy.id ? meterWarning : undefined}
                  />
                  <TenantEditor
                    key={current.tenancy.id}
                    tenancy={current.tenancy}
                    types={types}
                    onChanged={replaceTenancy}
                  />
                  <MoveOutPanel
                    key={`tra-${current.tenancy.id}`}
                    tenancy={current.tenancy}
                    onNoticed={replaceTenancy}
                    onMovedOut={(t) => {
                      removeTenancy(t);
                      setSelected(null);
                    }}
                  />
                </>
              ) : current.status.key === "empty" ? (
                <CheckInForm
                  key={`vao-${current.room.id}`}
                  room={current.room}
                  types={types}
                  onDone={async (t, failed) => {
                    // Giữ phòng đang chọn để thấy (và sửa được) số đồng hồ lúc nhận.
                    replaceTenancy(t);
                    setMeterWarning(failed ? { tenancyId: t.id, ...failed } : null);
                  }}
                />
              ) : (
                <p className="text-muted">
                  {current.status.key === "family"
                    ? "Phòng người nhà: không thu tiền phòng, không có người thuê."
                    : "Phòng này không cho thuê."}
                </p>
              )}
            </div>
          )}
        </aside>
      </div>
    </div>
  );
}
