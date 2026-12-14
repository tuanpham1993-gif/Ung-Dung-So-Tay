"use client";
// Tổng quan (FR-ADM-02)
import Link from "next/link";

import { Card, Stat, StatusBadge } from "@/features/admin/components/ui";
import { daysBetween, DEMO_TODAY, formatDate, PLAN_LABEL, STATUS_LABEL } from "@/features/admin/labels";
import { useAdmin } from "@/features/admin/store";
import type { HouseholdStatus } from "@/features/admin/types";
import { formatVnd } from "@/lib/money";

const STATUSES: HouseholdStatus[] = ["dung_thu", "tra_phi", "an_han", "mien_phi"];

export default function AdminOverviewPage() {
  const { households, payments, transactions } = useAdmin();
  const month = DEMO_TODAY.slice(0, 7);
  const revenueThisMonth = payments.filter((p) => p.paidOn.startsWith(month)).reduce((s, p) => s + p.amount, 0);
  const unmatched = transactions.filter((t) => !t.matchedHouseholdId).length;
  const expiring = households
    .filter((h) => h.expiresOn && h.status !== "mien_phi")
    .map((h) => ({ h, left: daysBetween(DEMO_TODAY, h.expiresOn!) }))
    .filter(({ left }) => left <= 7)
    .sort((a, b) => a.left - b.left);

  return (
    <div className="flex flex-col gap-4">
      <h1 className="text-2xl font-bold">Tổng quan</h1>
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        {STATUSES.map((s) => (
          <Stat key={s} label={`Hộ ${STATUS_LABEL[s].toLowerCase()}`} value={households.filter((h) => h.status === s).length} />
        ))}
      </div>
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <Stat label="Doanh thu gói tháng này" value={formatVnd(revenueThisMonth)} hint={`Tháng ${month.slice(5)}/${month.slice(0, 4)}`} />
        <Stat
          label="Giao dịch chưa khớp"
          value={unmatched}
          hint={unmatched ? "Cần khớp tay ở mục Đối soát tiền gói" : "Đã khớp hết"}
        />
      </div>
      <Card title="Sắp hết hạn trong 7 ngày (và đang ân hạn)">
        {expiring.length === 0 ? (
          <p className="text-gray-600">Không có hộ nào.</p>
        ) : (
          <ul className="divide-y divide-gray-100">
            {expiring.map(({ h, left }) => (
              <li key={h.id} className="flex flex-wrap items-center justify-between gap-2 py-3">
                <div>
                  <Link href={`/quan-tri/ho/${h.id}`} className="font-semibold text-teal-800 underline-offset-2 hover:underline">
                    {h.name}
                  </Link>
                  <div className="text-sm text-gray-600">
                    {PLAN_LABEL[h.plan]} · hết hạn {formatDate(h.expiresOn)} · {h.ownerPhone}
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <StatusBadge status={h.status} />
                  <span className={`text-sm font-medium ${left < 0 ? "text-red-700" : "text-amber-700"}`}>
                    {left < 0 ? `Quá hạn ${-left} ngày` : left === 0 ? "Hết hạn hôm nay" : `Còn ${left} ngày`}
                  </span>
                </div>
              </li>
            ))}
          </ul>
        )}
      </Card>
    </div>
  );
}
