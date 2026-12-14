"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { MobileShell, SectionTitle, StatusPill } from "@/components/mobile-shell";
import { Button } from "@/components/ui/button";
import { Icon } from "@/components/ui/icons";
import { formatVnd } from "@/lib/money";

export function MeterEntryDemo() {
  const [electricity, setElectricity] = useState(1340);
  const [water, setWater] = useState(2);
  const [saved, setSaved] = useState(false);
  const electricUsed = Math.max(0, electricity - 1248);
  const total = useMemo(() => 2_000_000 + electricUsed * 3_500 + water * 100_000 + 100_000, [electricUsed, water]);

  return (
    <MobileShell title="Chốt chỉ số phòng P3" backHref="/chu-nha" active="invoice">
      <div className="px-4 py-5">
        <div className="rounded-[28px] bg-gradient-to-br from-zalo to-[#43a4ff] p-5 text-white shadow-[0_16px_35px_rgba(0,104,255,0.22)]">
          <div className="flex items-center justify-between"><div><p className="text-sm text-blue-100">Kỳ tháng 12/2026</p><h2 className="mt-1 text-xl font-bold">Phòng P3 · Chị Lan</h2></div><StatusPill tone="blue">Bản nháp</StatusPill></div>
          <p className="mt-5 text-sm text-blue-100">Tạm tính theo chỉ số</p>
          <strong className="mt-1 block text-3xl">{formatVnd(total)}</strong>
        </div>

        <section className="mt-6">
          <SectionTitle title="Điện và nước" />
          <div className="card-shadow space-y-5 rounded-2xl bg-white p-4">
            <label className="block">
              <span className="mb-2 flex items-center justify-between"><strong className="text-base">Chỉ số điện mới</strong><span className="text-sm text-slate-500">Cũ: 1.248 kWh</span></span>
              <div className="flex min-h-14 items-center rounded-2xl border-2 border-blue-100 bg-blue-50/50 px-4 focus-within:border-zalo">
                <Icon name="zap" className="mr-3 h-5 w-5 text-zalo" />
                <input aria-label="Chỉ số điện mới" className="min-w-0 flex-1 bg-transparent text-lg font-bold outline-none" inputMode="numeric" type="number" value={electricity} onChange={(event) => { setElectricity(Number(event.target.value)); setSaved(false); }} />
                <span className="text-sm text-slate-500">kWh</span>
              </div>
              <p className="mt-2 text-sm text-slate-500">Tiêu thụ {electricUsed} số × 3.500đ = <strong className="text-slate-800">{formatVnd(electricUsed * 3_500)}</strong></p>
            </label>
            <label className="block">
              <span className="mb-2 flex items-center justify-between"><strong className="text-base">Số người tính nước</strong><span className="text-sm text-slate-500">100.000đ/người</span></span>
              <div className="flex min-h-14 items-center rounded-2xl border border-slate-200 px-4 focus-within:border-zalo">
                <Icon name="users" className="mr-3 h-5 w-5 text-zalo" />
                <input aria-label="Số người tính nước" className="min-w-0 flex-1 bg-transparent text-lg font-bold outline-none" inputMode="numeric" type="number" min="0" value={water} onChange={(event) => { setWater(Number(event.target.value)); setSaved(false); }} />
                <span className="text-sm text-slate-500">người</span>
              </div>
            </label>
            <button type="button" className="flex min-h-14 w-full items-center justify-center gap-2 rounded-2xl border border-dashed border-blue-300 bg-blue-50 text-base font-semibold text-zalo active:bg-blue-100">
              <Icon name="camera" className="h-5 w-5" /> Chụp ảnh đồng hồ
            </button>
          </div>
        </section>

        <section className="mt-6">
          <SectionTitle title="Hóa đơn điện lực" />
          <div className="card-shadow flex items-center gap-3 rounded-2xl bg-white p-4">
            <span className="grid h-12 w-12 place-items-center rounded-2xl bg-amber-50 text-amber-600"><Icon name="file" className="h-6 w-6" /></span>
            <span className="min-w-0 flex-1"><strong className="block">EVN_T12_2026.pdf</strong><span className="text-sm text-slate-500">Đã tải lên · 1,2 MB</span></span>
            <Icon name="check-circle" className="h-6 w-6 text-emerald-500" />
          </div>
        </section>

        {saved ? <div role="status" className="mt-4 flex items-center gap-2 rounded-2xl bg-emerald-50 p-4 text-sm font-semibold text-emerald-700"><Icon name="check-circle" className="h-5 w-5" />Đã lưu chỉ số mẫu thành công.</div> : null}
        <div className="mt-6 grid grid-cols-2 gap-3">
          <Button variant="secondary" onClick={() => setSaved(true)}>Lưu nháp</Button>
          <Link href="/chu-nha/hoa-don" className="inline-flex min-h-12 items-center justify-center gap-2 rounded-2xl bg-zalo px-4 text-base font-bold text-white shadow-[0_10px_24px_rgba(0,104,255,0.22)]">Xem hóa đơn <Icon name="chevron-right" className="h-5 w-5" /></Link>
        </div>
      </div>
    </MobileShell>
  );
}
