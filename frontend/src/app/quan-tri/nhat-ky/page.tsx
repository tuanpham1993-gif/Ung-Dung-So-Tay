"use client";
// Nhật ký quản trị (FR-ADM-06): mọi thao tác của quản trị kèm lý do.
import { useState } from "react";

import { Card, inputClass } from "@/features/admin/components/ui";
import { formatDate } from "@/features/admin/labels";
import { useAdmin } from "@/features/admin/store";

export default function AdminLogPage() {
  const { logs, households } = useAdmin();
  const [householdId, setHouseholdId] = useState("");
  const nameOf = (id: string | null) => (id ? households.find((h) => h.id === id)?.name ?? id : "Toàn hệ thống");
  const rows = logs.filter((l) => !householdId || l.householdId === householdId);

  return (
    <div className="flex flex-col gap-4">
      <h1 className="text-2xl font-bold">Nhật ký quản trị</h1>
      <Card>
        <select className={`${inputClass} w-full sm:w-80`} value={householdId} onChange={(e) => setHouseholdId(e.target.value)}>
          <option value="">Mọi hộ</option>
          {households.map((h) => <option key={h.id} value={h.id}>{h.id} · {h.name}</option>)}
        </select>
      </Card>
      <Card title={`${rows.length} thao tác`}>
        <ul className="divide-y divide-gray-100">
          {rows.map((l) => (
            <li key={l.id} className="py-3">
              <div className="font-semibold">{l.action}</div>
              <div className="text-sm text-gray-600">
                {formatDate(l.at)} {l.at.slice(11, 16)} · {l.actor} · {nameOf(l.householdId)}
              </div>
              <div className="text-base">Lý do: {l.reason}</div>
            </li>
          ))}
        </ul>
      </Card>
    </div>
  );
}
