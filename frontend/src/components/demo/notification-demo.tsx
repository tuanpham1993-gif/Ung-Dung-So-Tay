"use client";

import { useState } from "react";
import { MobileShell, SectionTitle, StatusPill } from "@/components/mobile-shell";
import { Button } from "@/components/ui/button";
import { Icon } from "@/components/ui/icons";
import { notifications } from "@/lib/demo-data";

export function NotificationDemo() {
  const [sent, setSent] = useState<string[]>([]);
  const [auto, setAuto] = useState(true);
  return (
    <MobileShell title="Thông báo & nhắc nợ" backHref="/chu-nha" active="notice">
      <div className="px-4 py-5">
        <div className="rounded-[28px] bg-gradient-to-br from-zalo to-[#43a4ff] p-5 text-white">
          <div className="flex items-start gap-3"><span className="grid h-12 w-12 place-items-center rounded-2xl bg-white/18"><Icon name="bell" className="h-6 w-6" /></span><div><p className="text-sm text-blue-100">Cần chú ý hôm nay</p><strong className="mt-1 block text-2xl">2 phòng chưa đóng tiền</strong></div></div>
          <button type="button" onClick={() => setAuto(!auto)} className="mt-5 flex min-h-14 w-full items-center justify-between rounded-2xl bg-white/14 px-4 text-left"><span><strong className="block">Tự động nhắc nợ</strong><small className="text-blue-100">Sau hạn đóng 1 ngày</small></span><span className={`relative h-7 w-12 rounded-full transition ${auto ? "bg-white" : "bg-white/25"}`}><span className={`absolute top-1 h-5 w-5 rounded-full transition ${auto ? "left-6 bg-zalo" : "left-1 bg-white"}`} /></span></button>
        </div>

        <section className="mt-6">
          <SectionTitle title="Danh sách thông báo" />
          <div className="space-y-3">
            {notifications.map((item) => {
              const isSent = sent.includes(item.room);
              return <article key={item.room} className="card-shadow rounded-2xl bg-white p-4"><div className="flex items-start gap-3"><span className={`grid h-12 w-12 shrink-0 place-items-center rounded-2xl font-bold ${item.tone === "red" ? "bg-red-50 text-red-600" : item.tone === "amber" ? "bg-amber-50 text-amber-600" : "bg-emerald-50 text-emerald-600"}`}>{item.room}</span><div className="min-w-0 flex-1"><strong className="block text-sm leading-5">{item.title}</strong><span className="mt-1 block text-xs text-slate-500">{item.detail}</span></div>{isSent ? <StatusPill tone="green">Đã gửi</StatusPill> : null}</div>{item.tone !== "green" ? <Button onClick={() => setSent((current) => [...new Set([...current, item.room])])} variant={isSent ? "ghost" : "secondary"} className="mt-4 w-full" disabled={isSent}><Icon name={isSent ? "check" : "send"} className="h-4 w-4" />{isSent ? "Đã nhắc qua Zalo" : "Gửi nhắc qua Zalo"}</Button> : null}</article>;
            })}
          </div>
        </section>
      </div>
    </MobileShell>
  );
}
