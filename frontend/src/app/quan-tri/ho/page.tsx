"use client";
// Danh sách hộ (FR-ADM-03)
import Link from "next/link";
import { useState } from "react";

import { Card, inputClass, StatusBadge } from "@/features/admin/components/ui";
import { ACCOUNT_LABEL, formatDate, PLAN_LABEL, STATUS_LABEL } from "@/features/admin/labels";
import { useAdmin } from "@/features/admin/store";
import type { HouseholdStatus, PlanCode } from "@/features/admin/types";

export default function HouseholdListPage() {
  const { households } = useAdmin();
  const [q, setQ] = useState("");
  const [plan, setPlan] = useState<PlanCode | "">("");
  const [status, setStatus] = useState<HouseholdStatus | "">("");

  const norm = (s: string) => s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/đ/g, "d").replace(/\s/g, "");
  const rows = households.filter(
    (h) =>
      (!q || norm(h.name + h.ownerName + h.ownerPhone).includes(norm(q))) &&
      (!plan || h.plan === plan) &&
      (!status || h.status === status),
  );

  return (
    <div className="flex flex-col gap-4">
      <h1 className="text-2xl font-bold">Danh sách hộ</h1>
      <Card>
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
          <input className={inputClass} placeholder="Tìm tên hộ, chủ nhà, số điện thoại" value={q} onChange={(e) => setQ(e.target.value)} />
          <select className={inputClass} value={plan} onChange={(e) => setPlan(e.target.value as PlanCode | "")}>
            <option value="">Mọi gói</option>
            {Object.entries(PLAN_LABEL).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
          </select>
          <select className={inputClass} value={status} onChange={(e) => setStatus(e.target.value as HouseholdStatus | "")}>
            <option value="">Mọi trạng thái</option>
            {Object.entries(STATUS_LABEL).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
          </select>
        </div>
      </Card>
      <Card title={`${rows.length} hộ`}>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[640px] text-left text-base">
            <thead className="text-sm text-gray-600">
              <tr className="border-b border-gray-200">
                <th className="py-2 pr-3">Hộ</th>
                <th className="py-2 pr-3">Chủ nhà</th>
                <th className="py-2 pr-3">Phòng</th>
                <th className="py-2 pr-3">Gói</th>
                <th className="py-2 pr-3">Hết hạn</th>
                <th className="py-2">Tài khoản</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((h) => (
                <tr key={h.id} className="border-b border-gray-100">
                  <td className="py-3 pr-3">
                    <Link href={`/quan-tri/ho/${h.id}`} className="font-semibold text-teal-800 hover:underline">{h.name}</Link>
                  </td>
                  <td className="py-3 pr-3">{h.ownerName}<div className="text-sm text-gray-500">{h.ownerPhone}</div></td>
                  <td className="py-3 pr-3">{h.rooms}</td>
                  <td className="py-3 pr-3">{PLAN_LABEL[h.plan]}<div className="mt-1"><StatusBadge status={h.status} /></div></td>
                  <td className="py-3 pr-3">{formatDate(h.expiresOn)}</td>
                  <td className={`py-3 ${h.accountStatus === "bi_khoa" ? "font-medium text-red-700" : ""}`}>{ACCOUNT_LABEL[h.accountStatus]}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
}
