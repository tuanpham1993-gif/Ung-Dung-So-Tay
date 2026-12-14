"use client";

import { useState } from "react";
import { MobileShell, SectionTitle, StatusPill } from "@/components/mobile-shell";
import { Button } from "@/components/ui/button";
import { Icon } from "@/components/ui/icons";
import { invoiceLines } from "@/lib/demo-data";
import { formatVnd } from "@/lib/money";

export function InvoiceDemo() {
  const [sent, setSent] = useState(false);
  const total = invoiceLines.reduce((sum, line) => sum + line.amount, 0);

  return (
    <MobileShell title="Hóa đơn phòng P3" backHref="/chu-nha" active="invoice">
      <div className="px-4 py-5">
        <div className="mb-4 flex items-center justify-between gap-3"><div><p className="text-sm text-slate-500">Chị Lan · Tháng 12/2026</p><p className="mt-1 text-xs text-slate-400">Hạn đóng: 05/01/2027</p></div><StatusPill tone={sent ? "green" : "amber"}>{sent ? "Đã gửi" : "Chờ gửi"}</StatusPill></div>

        <section className="overflow-hidden rounded-[28px] border border-blue-100 bg-white card-shadow">
          <div className="bg-zalo-soft p-4">
            <div className="flex items-center gap-2 text-zalo"><Icon name="camera" className="h-5 w-5" /><strong className="text-sm">Đọc tự động từ ảnh đồng hồ</strong></div>
            <div className="mt-3 grid grid-cols-2 gap-3">
              <div className="rounded-2xl bg-white p-3"><span className="text-xs text-slate-500">Điện (số)</span><strong className="mt-1 block">1.248 → 1.340</strong></div>
              <div className="rounded-2xl bg-white p-3"><span className="text-xs text-slate-500">Nước (theo người)</span><strong className="mt-1 block">2 người</strong></div>
            </div>
          </div>
          <div className="p-4">
            <div className="grid grid-cols-[1fr_1.25fr_auto] gap-2 border-b border-slate-100 pb-2 text-xs text-slate-500"><span>Khoản</span><span>Chi tiết</span><span>Thành tiền</span></div>
            {invoiceLines.map((line) => (
              <div key={line.label} className="grid min-h-12 grid-cols-[1fr_1.25fr_auto] items-center gap-2 border-b border-slate-100 text-sm last:border-0">
                <strong className="font-medium">{line.label}</strong><span className="text-slate-500">{line.detail}</span><span>{formatVnd(line.amount)}</span>
              </div>
            ))}
            <div className="mt-2 flex items-center justify-between border-t-2 border-slate-900 pt-4"><strong>Tổng cộng</strong><strong className="text-xl text-zalo">{formatVnd(total)}</strong></div>
          </div>
        </section>

        <section className="mt-5">
          <SectionTitle title="Nội dung gửi người thuê" />
          <div className="card-shadow rounded-2xl bg-white p-4 text-sm leading-6 text-slate-600">
            Chào chị Lan, hóa đơn phòng P3 tháng 12 là <strong className="text-slate-900">{formatVnd(total)}</strong>. Chị vui lòng thanh toán trước ngày 05/01. Cảm ơn chị!
          </div>
        </section>

        {sent ? <div role="status" className="mt-4 flex items-center gap-2 rounded-2xl bg-emerald-50 p-4 text-sm font-semibold text-emerald-700"><Icon name="check-circle" className="h-5 w-5" />Đã mô phỏng gửi hóa đơn qua Zalo.</div> : null}
        <div className="mt-6 grid grid-cols-[0.8fr_1.2fr] gap-3">
          <Button variant="secondary"><Icon name="file" className="h-5 w-5" />Xem PDF</Button>
          <Button onClick={() => setSent(true)} disabled={sent}><Icon name={sent ? "check" : "send"} className="h-5 w-5" />{sent ? "Đã gửi" : "Gửi qua Zalo"}</Button>
        </div>
      </div>
    </MobileShell>
  );
}
