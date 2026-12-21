// Việc của kỳ và các điều cần để ý trên trang chủ Sổ tay cho thuê (ảnh 01-Main). Hàm thuần, có test.
import type { Collection } from "@/features/billing/api";

export type Step = {
  key: "readings" | "utility" | "invoices" | "send" | "collect";
  title: string;
  detail: string;
  done: boolean;
  action: { label: string; href: string };
};

export type Facts = {
  readings: { total: number; filled: number } | null;
  /** null = chưa biết (không tải được). */
  hasUtilityBill: boolean | null;
  invoices: { total: number; draft: number; sum: number };
  rooms: { billed: number; paid: number };
};

const money = (n: number) => `${n.toLocaleString("vi-VN")}đ`;

/** Gom số liệu của kỳ từ bảng thu (không tính hóa đơn điều chỉnh). */
export function summarize(data: Collection) {
  const tenants = data.groups.flatMap((g) => g.rooms.flatMap((r) => r.tenants.map((t) => ({ room: r, tenant: t }))));
  const invoices = tenants.flatMap(({ tenant }) => tenant.invoices.filter((i) => i.kind !== "adjustment"));
  const billed = tenants.filter(({ tenant }) => tenant.billed > 0);
  const rentals = data.groups.flatMap((g) => g.rooms).filter((r) => r.room_type === "rental");
  return {
    invoices: {
      total: invoices.length,
      draft: invoices.filter((i) => i.status === "draft").length,
      sum: invoices.reduce((s, i) => s + i.total, 0),
    },
    rooms: {
      billed: billed.length,
      paid: billed.filter(({ tenant }) => tenant.owed <= 0).length,
    },
    rentalRooms: rentals.length,
    occupied: rentals.filter((r) => r.tenants.length > 0).length,
    empty: rentals.filter((r) => r.tenants.length === 0).map((r) => r.room_code),
    debtors: tenants
      .filter(({ tenant }) => tenant.owed > 0)
      .map(({ room, tenant }) => ({ room: room.room_code, tenant }))
      .sort((a, b) => b.tenant.owed - a.tenant.owed),
    draftRooms: tenants
      .filter(({ tenant }) => tenant.invoices.some((i) => i.kind !== "adjustment" && i.status === "draft"))
      .map(({ room }) => room.room_code),
    paidRooms: billed.filter(({ tenant }) => tenant.owed <= 0).map(({ room }) => room.room_code),
  };
}

/** 5 bước của kỳ, thứ tự cố định; bước đầu tiên chưa xong là "việc tiếp theo". */
export function periodSteps(f: Facts): Step[] {
  const r = f.readings;
  const readingsDone = r !== null && r.total > 0 && r.filled === r.total;
  return [
    {
      key: "readings",
      title: "Chốt điện nước",
      detail:
        r === null
          ? "Chưa đọc được số liệu"
          : `${r.filled}/${r.total} đồng hồ${readingsDone ? "" : ` · còn thiếu ${r.total - r.filled}`}`,
      done: readingsDone,
      action: { label: readingsDone ? "Xem" : "Nhập số", href: "/chu-nha/chi-so" },
    },
    {
      key: "utility",
      title: "Nhập hóa đơn điện lực",
      detail: f.hasUtilityBill === null ? "Chưa đọc được số liệu" : f.hasUtilityBill ? "Đã nhập" : "Chưa nhập",
      done: f.hasUtilityBill === true,
      action: { label: f.hasUtilityBill ? "Xem" : "Nhập ngay", href: "/chu-nha/chi-so" },
    },
    {
      key: "invoices",
      title: "Lập và xem trước hóa đơn",
      detail: f.invoices.total > 0 ? `${f.invoices.total} hóa đơn · ${money(f.invoices.sum)}` : "Chưa lập hóa đơn",
      done: f.invoices.total > 0,
      action: { label: f.invoices.total > 0 ? "Xem" : "Lập hóa đơn", href: "/chu-nha/hoa-don" },
    },
    {
      key: "send",
      title: "Gửi hóa đơn cho người thuê",
      detail:
        f.invoices.total === 0
          ? "Chưa có hóa đơn để gửi"
          : `Đã gửi ${f.invoices.total - f.invoices.draft}/${f.invoices.total} · còn ${f.invoices.draft} nháp`,
      done: f.invoices.total > 0 && f.invoices.draft === 0,
      action: { label: f.invoices.draft > 0 ? `Gửi ${f.invoices.draft} hóa đơn` : "Xem", href: "/chu-nha/hoa-don" },
    },
    {
      key: "collect",
      title: "Theo dõi thu tiền",
      detail: f.rooms.billed === 0 ? "Chưa có phòng nào cần thu" : `Đã thu đủ ${f.rooms.paid}/${f.rooms.billed} phòng`,
      done: f.rooms.billed > 0 && f.rooms.paid === f.rooms.billed,
      action: { label: "Xem ai chưa đóng", href: "/chu-nha/thanh-toan" },
    },
  ];
}

export type Notice = { title: string; text: string };

/** Điều cần để ý: phòng quá hạn, hóa đơn điện lực chưa nhập, phòng báo trả, hóa đơn nháp. */
export function notices(
  summary: ReturnType<typeof summarize>,
  hasUtilityBill: boolean | null,
  leaving: { room: string; date: string }[],
): Notice[] {
  const out: Notice[] = [];
  for (const { room, tenant } of summary.debtors.filter((d) => d.tenant.status === "overdue")) {
    out.push({ title: `${room} quá hạn đóng tiền`, text: `${tenant.tenant_name} còn nợ ${money(tenant.owed)}.` });
  }
  if (hasUtilityBill === false) {
    out.push({
      title: "Hóa đơn điện lực chưa nhập",
      text: "Nhập để app tính chênh lệch điện của nhà (BR-21).",
    });
  }
  for (const l of leaving) {
    out.push({ title: `${l.room} báo trả phòng ngày ${l.date}`, text: "Chuẩn bị chốt số cuối và tất toán cọc." });
  }
  if (summary.draftRooms.length > 0) {
    out.push({
      title: `${summary.draftRooms.length} hóa đơn còn ở dạng nháp`,
      text: `${summary.draftRooms.join(", ")} chưa gửi cho người thuê.`,
    });
  }
  return out;
}
