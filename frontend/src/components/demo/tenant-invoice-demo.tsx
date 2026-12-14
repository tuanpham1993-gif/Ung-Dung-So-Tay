"use client";

import { useState } from "react";
import { MobileShell, StatusPill } from "@/components/mobile-shell";
import { Button } from "@/components/ui/button";
import { Icon } from "@/components/ui/icons";
import { invoiceLines } from "@/lib/demo-data";
import { formatVnd } from "@/lib/money";

const qrCells = [0,1,2,3,4,6,8,9,10,11,12,14,16,18,20,22,24,26,28,30,32,34,36,38,40,42,44,46,48,50,52,54,56,58,60,62,64,66,68,70,72,74,76,78,80,82,84,86,88,90,92,94,96,98,100,102,104,106,108,110,112,114,116,118,120,122,124,126,128,130,132,134,136,138,140,142,144,146,148,150,152,154,156,158,160,162,164,166,168,170,172,174,176,178,180,182,184,186,188,190,192,194,196,198,200,202,204,206,208,210,212,214,216,218,220,222,224];

function DemoQr() {
  return (
    <div aria-label="Mã VietQR minh họa" className="relative mx-auto grid h-52 w-52 grid-cols-[repeat(15,minmax(0,1fr))] grid-rows-[repeat(15,minmax(0,1fr))] gap-[2px] rounded-2xl bg-white p-4 shadow-inner">
      {Array.from({ length: 225 }, (_, index) => <span key={index} className={qrCells.includes(index) || (index * 7 + index % 5) % 11 < 3 ? "bg-slate-950" : "bg-transparent"} />)}
      <span className="absolute inset-0 grid place-items-center"><span className="grid h-10 w-10 place-items-center rounded-xl border-4 border-white bg-zalo text-xs font-bold text-white">NM</span></span>
    </div>
  );
}

export function TenantInvoiceDemo() {
  const [showQr, setShowQr] = useState(false);
  const [copied, setCopied] = useState(false);
  const total = invoiceLines.reduce((sum, line) => sum + line.amount, 0);

  async function copyTransfer() {
    await navigator.clipboard?.writeText("P3 T12 2026");
    setCopied(true);
  }

  return (
    <MobileShell title="Hóa đơn tháng 12" backHref="/nguoi-thue" role="tenant" active={showQr ? "payment" : "invoice"}>
      <div className="px-4 py-5">
        {!showQr ? (
          <>
            <div className="mb-4 flex items-center justify-between gap-3"><div><p className="text-sm font-semibold">Chị Lan · Phòng P3</p><span className="text-xs text-slate-500">Hạn đóng 05/01/2027</span></div><StatusPill tone="red">Chưa thanh toán</StatusPill></div>
            <section className="overflow-hidden rounded-[28px] bg-white card-shadow">
              <div className="bg-zalo-soft p-4"><div className="flex items-center gap-2 text-sm font-semibold text-zalo"><Icon name="camera" className="h-5 w-5" />Chỉ số có ảnh đối chiếu</div><div className="mt-3 grid grid-cols-2 gap-3"><div className="rounded-2xl bg-white p-3"><span className="text-xs text-slate-500">Điện</span><strong className="mt-1 block">1.248 → 1.340</strong></div><div className="rounded-2xl bg-white p-3"><span className="text-xs text-slate-500">Nước</span><strong className="mt-1 block">2 người</strong></div></div></div>
              <div className="p-4">
                {invoiceLines.map((line) => <div key={line.label} className="flex min-h-14 items-center justify-between gap-3 border-b border-slate-100 last:border-0"><div><strong className="block text-sm">{line.label}</strong><span className="text-xs text-slate-500">{line.detail}</span></div><span className="text-sm font-medium">{formatVnd(line.amount)}</span></div>)}
                <div className="mt-2 flex items-center justify-between border-t-2 border-slate-900 pt-4"><strong>Tổng cộng</strong><strong className="text-xl text-zalo">{formatVnd(total)}</strong></div>
              </div>
            </section>
            <div className="mt-4 rounded-2xl bg-white p-4 card-shadow"><div className="flex items-center gap-3"><span className="grid h-12 w-12 place-items-center rounded-xl border border-slate-200 text-xs text-slate-400">PDF</span><p className="flex-1 text-sm leading-6 text-slate-600">Nếu có thắc mắc, chị nhắn chủ nhà trước ngày đóng tiền.</p></div></div>
            <div className="mt-6 grid grid-cols-[0.8fr_1.2fr] gap-3"><Button variant="secondary"><Icon name="phone" className="h-5 w-5" />Gọi chủ nhà</Button><Button onClick={() => setShowQr(true)}><Icon name="qr" className="h-5 w-5" />Quét VietQR</Button></div>
          </>
        ) : (
          <>
            <div className="text-center"><StatusPill tone="blue">VietQR · Bản demo</StatusPill><h2 className="mt-3 text-2xl font-bold">Thanh toán tiền phòng</h2><p className="mt-1 text-sm text-slate-500">Mở app ngân hàng để quét mã</p></div>
            <div className="mt-5 rounded-[28px] bg-gradient-to-br from-zalo to-[#43a4ff] p-5 text-center text-white shadow-[0_16px_35px_rgba(0,104,255,0.22)]"><p className="text-sm text-blue-100">Số tiền cần chuyển</p><strong className="mt-1 block text-3xl">{formatVnd(total)}</strong><div className="mt-5"><DemoQr /></div><p className="mt-4 text-xs text-blue-100">Mã minh họa, không dùng để chuyển tiền thật</p></div>
            <div className="mt-4 rounded-2xl bg-white p-4 card-shadow"><div className="flex items-center justify-between gap-3 border-b border-slate-100 pb-3"><span className="text-sm text-slate-500">Ngân hàng</span><strong>MB Bank · 0123 *** 789</strong></div><div className="flex items-center justify-between gap-3 pt-3"><div><span className="text-sm text-slate-500">Nội dung chuyển khoản</span><strong className="mt-1 block">P3 T12 2026</strong></div><button onClick={copyTransfer} className="grid h-11 w-11 place-items-center rounded-xl bg-zalo-soft text-zalo"><Icon name={copied ? "check" : "copy"} className="h-5 w-5" /></button></div></div>
            {copied ? <p role="status" className="mt-3 text-center text-sm font-semibold text-emerald-600">Đã sao chép nội dung chuyển khoản</p> : null}
            <Button variant="secondary" className="mt-5 w-full" onClick={() => setShowQr(false)}>Quay lại hóa đơn</Button>
          </>
        )}
      </div>
    </MobileShell>
  );
}
