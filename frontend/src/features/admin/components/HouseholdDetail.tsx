"use client";
// Chi tiết một hộ: thông tin, gói, lịch sử trả tiền gói, kích hoạt tay, hỗ trợ tài khoản.
// Quản trị KHÔNG thấy sổ chi tiêu, hóa đơn tiền phòng, người thuê (BR-23).
import Link from "next/link";
import { useState } from "react";

import { ACCOUNT_LABEL, daysBetween, DEMO_TODAY, formatDate, PLAN_LABEL } from "../labels";
import { priceOf, useAdmin } from "../store";
import type { PlanCode } from "../types";
import { formatVnd } from "@/lib/money";
import { ReasonDialog } from "./ReasonDialog";
import { Button, Card, Field, inputClass, StatusBadge } from "./ui";

type Dialog = null | "activate" | "reset" | "lock";
type PaidPlan = Exclude<PlanCode, "mien_phi">;

export function HouseholdDetail({ id }: { id: string }) {
  const { households, payments, settings, logs, activatePlan, resetOwnerPassword, setAccountLocked } = useAdmin();
  const h = households.find((x) => x.id === id);
  const [dialog, setDialog] = useState<Dialog>(null);
  const [plan, setPlan] = useState<PaidPlan>("tien_loi");
  const [months, setMonths] = useState(3);
  const [method, setMethod] = useState<"tien_mat" | "chuyen_khoan">("tien_mat");
  const [tempPassword, setTempPassword] = useState<string | null>(null);

  if (!h) {
    return (
      <Card>
        <p>Không tìm thấy hộ {id}.</p>
        <Link href="/quan-tri/ho" className="text-teal-800 underline">Về danh sách hộ</Link>
      </Card>
    );
  }

  const history = payments.filter((p) => p.householdId === h.id).sort((a, b) => b.paidOn.localeCompare(a.paidOn));
  const hLogs = logs.filter((l) => l.householdId === h.id);
  const left = h.expiresOn ? daysBetween(DEMO_TODAY, h.expiresOn) : null;
  const locked = h.accountStatus === "bi_khoa";
  const monthOptions = settings.prices.filter((p) => p.plan === plan).map((p) => p.months);

  return (
    <div className="flex flex-col gap-4">
      <div>
        <Link href="/quan-tri/ho" className="text-base text-teal-800 hover:underline">← Danh sách hộ</Link>
        <h1 className="mt-1 text-2xl font-bold">{h.name}</h1>
        <div className="mt-1 flex flex-wrap items-center gap-2 text-gray-600">
          <StatusBadge status={h.status} /> <span>Mã hộ {h.id} · tạo ngày {formatDate(h.createdOn)}</span>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <Card title="Gói hiện tại" action={<Button onClick={() => setDialog("activate")}>Kích hoạt / gia hạn tay</Button>}>
          <dl className="grid grid-cols-2 gap-y-2 text-base">
            <dt className="text-gray-600">Gói</dt><dd className="font-medium">{PLAN_LABEL[h.plan]}</dd>
            <dt className="text-gray-600">Hết hạn</dt>
            <dd className="font-medium">
              {formatDate(h.expiresOn)}
              {left !== null && <span className={`ml-2 text-sm ${left < 0 ? "text-red-700" : "text-gray-500"}`}>({left < 0 ? `quá ${-left} ngày` : `còn ${left} ngày`})</span>}
            </dd>
            <dt className="text-gray-600">Số phòng</dt>
            <dd className="font-medium">
              {h.rooms}
              {settings.roomLimit[h.plan] !== null && h.rooms > settings.roomLimit[h.plan]! && (
                <span className="ml-2 text-sm text-red-700">vượt giới hạn {settings.roomLimit[h.plan]} phòng</span>
              )}
            </dd>
          </dl>
        </Card>

        <Card title="Tài khoản chủ nhà">
          <dl className="grid grid-cols-2 gap-y-2 text-base">
            <dt className="text-gray-600">Chủ nhà</dt><dd className="font-medium">{h.ownerName}</dd>
            <dt className="text-gray-600">Điện thoại</dt><dd className="font-medium">{h.ownerPhone}</dd>
            <dt className="text-gray-600">Trạng thái</dt>
            <dd className={`font-medium ${locked ? "text-red-700" : ""}`}>{ACCOUNT_LABEL[h.accountStatus]}</dd>
          </dl>
          <div className="mt-4 flex flex-wrap gap-2">
            <Button variant="secondary" onClick={() => setDialog("reset")}>Đặt lại mật khẩu</Button>
            <Button variant={locked ? "secondary" : "danger"} onClick={() => setDialog("lock")}>
              {locked ? "Mở khóa tài khoản" : "Khóa tài khoản"}
            </Button>
          </div>
          {tempPassword && (
            <p className="mt-3 rounded-lg bg-teal-50 p-3 text-base">
              Mật khẩu tạm: <b className="font-mono">{tempPassword}</b> – đọc cho chủ nhà qua điện thoại. Chủ nhà phải đổi ở lần đăng nhập sau.
            </p>
          )}
        </Card>
      </div>

      <Card title="Lịch sử trả tiền gói">
        {history.length === 0 ? (
          <p className="text-gray-600">Chưa trả tiền gói lần nào.</p>
        ) : (
          <ul className="divide-y divide-gray-100">
            {history.map((p) => (
              <li key={p.id} className="flex flex-wrap justify-between gap-2 py-2">
                <span>{formatDate(p.paidOn)} · {PLAN_LABEL[p.plan]} {p.months} tháng · {p.method === "tien_mat" ? "Tiền mặt" : "Chuyển khoản"}</span>
                <span className="font-semibold">{formatVnd(p.amount)}</span>
                {p.note && <span className="w-full text-sm text-gray-500">{p.note}</span>}
              </li>
            ))}
          </ul>
        )}
      </Card>

      <Card title="Nhật ký quản trị của hộ này">
        {hLogs.length === 0 ? <p className="text-gray-600">Chưa có thao tác nào.</p> : (
          <ul className="divide-y divide-gray-100">
            {hLogs.map((l) => (
              <li key={l.id} className="py-2">
                <div className="font-medium">{l.action}</div>
                <div className="text-sm text-gray-600">{formatDate(l.at)} {l.at.slice(11, 16)} · {l.actor} · Lý do: {l.reason}</div>
              </li>
            ))}
          </ul>
        )}
      </Card>

      <p className="rounded-lg border border-dashed border-gray-300 p-3 text-sm text-gray-600">
        Quản trị không xem được sổ chi tiêu, hóa đơn tiền phòng và thông tin người thuê của hộ (BR-23).
      </p>

      {dialog === "activate" && (
        <ReasonDialog
          title={`Kích hoạt / gia hạn tay – ${h.name}`}
          confirmLabel="Kích hoạt"
          onClose={() => setDialog(null)}
          onConfirm={(reason) => {
            activatePlan({ householdId: h.id, plan, months, amount: priceOf(settings, plan, months), method, reason });
            setDialog(null);
          }}
        >
          <div className="grid grid-cols-2 gap-3">
            <Field label="Gói">
              <select className={inputClass} value={plan} onChange={(e) => setPlan(e.target.value as PaidPlan)}>
                <option value="tien_loi">Tiện lợi</option>
                <option value="nha_lon">Nhà lớn</option>
              </select>
            </Field>
            <Field label="Thời hạn">
              <select className={inputClass} value={months} onChange={(e) => setMonths(Number(e.target.value))}>
                {monthOptions.map((m) => <option key={m} value={m}>{m} tháng</option>)}
              </select>
            </Field>
          </div>
          <Field label="Hình thức nhận tiền">
            <select className={inputClass} value={method} onChange={(e) => setMethod(e.target.value as "tien_mat" | "chuyen_khoan")}>
              <option value="tien_mat">Tiền mặt</option>
              <option value="chuyen_khoan">Chuyển khoản (sai nội dung)</option>
            </select>
          </Field>
          <p className="text-base">Số tiền: <b>{formatVnd(priceOf(settings, plan, months))}</b></p>
        </ReasonDialog>
      )}
      {dialog === "reset" && (
        <ReasonDialog
          title={`Đặt lại mật khẩu – ${h.ownerName}`}
          confirmLabel="Đặt lại"
          onClose={() => setDialog(null)}
          onConfirm={(reason) => { setTempPassword(resetOwnerPassword(h.id, reason)); setDialog(null); }}
        >
          <p className="text-base text-gray-700">App tạo mật khẩu tạm; chủ nhà bắt buộc đổi ở lần đăng nhập sau.</p>
        </ReasonDialog>
      )}
      {dialog === "lock" && (
        <ReasonDialog
          title={locked ? "Mở khóa tài khoản chủ nhà" : "Khóa tài khoản chủ nhà"}
          confirmLabel={locked ? "Mở khóa" : "Khóa"}
          danger={!locked}
          onClose={() => setDialog(null)}
          onConfirm={(reason) => { setAccountLocked(h.id, !locked, reason); setDialog(null); }}
        >
          {!locked && <p className="text-base text-gray-700">Chỉ khóa khi vi phạm. Dữ liệu của hộ được giữ nguyên.</p>}
        </ReasonDialog>
      )}
    </div>
  );
}
