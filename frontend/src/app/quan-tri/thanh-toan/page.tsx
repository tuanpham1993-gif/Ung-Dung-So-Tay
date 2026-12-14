"use client";
// Đối soát tiền gói (FR-ADM-05): giao dịch vào tài khoản của app, khớp tay giao dịch chưa khớp.
import { useState } from "react";

import { ReasonDialog } from "@/features/admin/components/ReasonDialog";
import { Button, Card, Field, inputClass } from "@/features/admin/components/ui";
import { formatDate, PLAN_LABEL } from "@/features/admin/labels";
import { useAdmin } from "@/features/admin/store";
import type { BankTransaction, PlanCode } from "@/features/admin/types";
import { formatVnd } from "@/lib/money";

type PaidPlan = Exclude<PlanCode, "mien_phi">;

export default function ReconciliationPage() {
  const { transactions, households, settings, matchTransaction } = useAdmin();
  const [tab, setTab] = useState<"chua" | "da">("chua");
  const [tx, setTx] = useState<BankTransaction | null>(null);
  const [householdId, setHouseholdId] = useState("");
  const [planKey, setPlanKey] = useState("");

  const rows = transactions.filter((t) => (tab === "chua" ? !t.matchedHouseholdId : t.matchedHouseholdId));
  const nameOf = (id: string | null) => households.find((h) => h.id === id)?.name ?? "—";

  const open = (t: BankTransaction) => {
    const guess = settings.prices.find((p) => p.price === t.amount);
    setTx(t);
    setHouseholdId("");
    setPlanKey(guess ? `${guess.plan}:${guess.months}` : "");
  };

  return (
    <div className="flex flex-col gap-4">
      <h1 className="text-2xl font-bold">Đối soát tiền gói</h1>
      <div className="flex gap-2">
        <Button variant={tab === "chua" ? "primary" : "secondary"} onClick={() => setTab("chua")}>
          Chưa khớp ({transactions.filter((t) => !t.matchedHouseholdId).length})
        </Button>
        <Button variant={tab === "da" ? "primary" : "secondary"} onClick={() => setTab("da")}>Đã khớp</Button>
      </div>
      <Card>
        {rows.length === 0 ? <p className="text-gray-600">Không có giao dịch.</p> : (
          <ul className="divide-y divide-gray-100">
            {rows.map((t) => (
              <li key={t.id} className="flex flex-wrap items-center justify-between gap-3 py-3">
                <div>
                  <div className="font-semibold">{formatVnd(t.amount)}</div>
                  <div className="text-sm text-gray-600">{formatDate(t.receivedAt)} {t.receivedAt.slice(11, 16)} · Nội dung: “{t.content}”</div>
                  {t.matchedHouseholdId && <div className="text-sm text-emerald-700">Đã khớp: {nameOf(t.matchedHouseholdId)}</div>}
                </div>
                {!t.matchedHouseholdId && <Button onClick={() => open(t)}>Khớp tay</Button>}
              </li>
            ))}
          </ul>
        )}
      </Card>
      <p className="text-sm text-gray-600">
        Giao dịch đúng nội dung (ví dụ “ST H01 TL3”) được tự khớp qua webhook. Sai nội dung thì nằm ở đây chờ quản trị khớp tay.
      </p>

      {tx && (
        <ReasonDialog
          title={`Khớp tay giao dịch ${formatVnd(tx.amount)}`}
          confirmLabel="Khớp và kích hoạt gói"
          onClose={() => setTx(null)}
          onConfirm={(reason) => {
            if (!householdId || !planKey) return;
            const [plan, months] = planKey.split(":");
            matchTransaction({ transactionId: tx.id, householdId, plan: plan as PaidPlan, months: Number(months), reason });
            setTx(null);
          }}
        >
          <p className="text-base text-gray-700">Nội dung: “{tx.content}”</p>
          <Field label="Hộ">
            <select className={inputClass} value={householdId} onChange={(e) => setHouseholdId(e.target.value)}>
              <option value="">– Chọn hộ –</option>
              {households.map((h) => <option key={h.id} value={h.id}>{h.id} · {h.name}</option>)}
            </select>
          </Field>
          <Field label="Gói và thời hạn">
            <select className={inputClass} value={planKey} onChange={(e) => setPlanKey(e.target.value)}>
              <option value="">– Chọn gói –</option>
              {settings.prices.map((p) => (
                <option key={`${p.plan}:${p.months}`} value={`${p.plan}:${p.months}`}>
                  {PLAN_LABEL[p.plan]} {p.months} tháng – {formatVnd(p.price)}
                </option>
              ))}
            </select>
          </Field>
          {(!householdId || !planKey) && <p className="text-sm text-amber-700">Chọn hộ và gói trước khi khớp.</p>}
        </ReasonDialog>
      )}
    </div>
  );
}
