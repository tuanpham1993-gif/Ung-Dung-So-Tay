"use client";
// Bảng giá gói, số ngày dùng thử và ân hạn (FR-ADM-08). Giá mới chỉ áp cho lần mua sau.
import { useState } from "react";

import { ReasonDialog } from "@/features/admin/components/ReasonDialog";
import { Button, Card, Field, inputClass } from "@/features/admin/components/ui";
import { PLAN_LABEL } from "@/features/admin/labels";
import { useAdmin } from "@/features/admin/store";
import type { PlanSettings } from "@/features/admin/types";
import { formatVnd } from "@/lib/money";

export default function PlanPricePage() {
  const { settings, updateSettings } = useAdmin();
  const [draft, setDraft] = useState<PlanSettings>(settings);
  const [confirming, setConfirming] = useState(false);
  const changed = JSON.stringify(draft) !== JSON.stringify(settings);

  const setPrice = (i: number, price: number) =>
    setDraft((d) => ({ ...d, prices: d.prices.map((p, j) => (j === i ? { ...p, price } : p)) }));

  return (
    <div className="flex flex-col gap-4">
      <h1 className="text-2xl font-bold">Bảng giá gói</h1>
      <Card title="Giá theo thời hạn">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {(["tien_loi", "nha_lon"] as const).map((plan) => (
            <div key={plan}>
              <h3 className="mb-2 font-semibold">{PLAN_LABEL[plan]}</h3>
              <div className="flex flex-col gap-2">
                {draft.prices.map((p, i) => p.plan === plan && (
                  <label key={i} className="flex items-center gap-3">
                    <span className="w-20 text-base">{p.months} tháng</span>
                    <input
                      type="number" min={0} step={1000} className={`${inputClass} w-36`}
                      value={p.price} onChange={(e) => setPrice(i, Number(e.target.value))}
                    />
                    <span className="text-sm text-gray-500">{formatVnd(p.price)}</span>
                  </label>
                ))}
              </div>
            </div>
          ))}
        </div>
      </Card>
      <Card title="Dùng thử, ân hạn, giới hạn phòng">
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <Field label="Số ngày dùng thử">
            <input type="number" min={0} className={inputClass} value={draft.trialDays}
              onChange={(e) => setDraft({ ...draft, trialDays: Number(e.target.value) })} />
          </Field>
          <Field label="Số ngày ân hạn">
            <input type="number" min={0} className={inputClass} value={draft.graceDays}
              onChange={(e) => setDraft({ ...draft, graceDays: Number(e.target.value) })} />
          </Field>
          <Field label="Phòng tối đa – Miễn phí">
            <input type="number" min={1} className={inputClass} value={draft.roomLimit.mien_phi ?? 0}
              onChange={(e) => setDraft({ ...draft, roomLimit: { ...draft.roomLimit, mien_phi: Number(e.target.value) } })} />
          </Field>
          <Field label="Phòng tối đa – Tiện lợi">
            <input type="number" min={1} className={inputClass} value={draft.roomLimit.tien_loi ?? 0}
              onChange={(e) => setDraft({ ...draft, roomLimit: { ...draft.roomLimit, tien_loi: Number(e.target.value) } })} />
          </Field>
        </div>
        <p className="mt-2 text-sm text-gray-600">Gói Nhà lớn không giới hạn số phòng.</p>
      </Card>
      <div className="flex flex-wrap items-center gap-3">
        <Button disabled={!changed} onClick={() => setConfirming(true)}>Lưu thay đổi</Button>
        <Button variant="secondary" disabled={!changed} onClick={() => setDraft(settings)}>Hoàn tác</Button>
        <span className="text-sm text-gray-600">Giá mới chỉ áp cho lần mua sau; gói đang dùng không đổi.</span>
      </div>
      {confirming && (
        <ReasonDialog
          title="Lưu bảng giá mới"
          confirmLabel="Lưu"
          onClose={() => setConfirming(false)}
          onConfirm={(reason) => { updateSettings(draft, reason); setConfirming(false); }}
        />
      )}
    </div>
  );
}
