"use client";

import { useMemo, useState } from "react";
import { MobileShell, SectionTitle, StatusPill } from "@/components/mobile-shell";
import { Button } from "@/components/ui/button";
import { Icon } from "@/components/ui/icons";
import { rooms } from "@/lib/demo-data";
import { formatVnd } from "@/lib/money";

type Tab = "unpaid" | "paid" | "waiting";

export function PaymentDemo() {
  const [tab, setTab] = useState<Tab>("unpaid");
  const [paidRooms, setPaidRooms] = useState<string[]>([]);
  const [message, setMessage] = useState("");
  const unpaid = rooms.filter((room) => (room.status === "unpaid" || room.status === "late") && !paidRooms.includes(room.id));
  const paid = rooms.filter((room) => room.status === "paid" || paidRooms.includes(room.id));
  const visible = tab === "unpaid" ? unpaid : tab === "paid" ? paid : [];
  const totalCollected = useMemo(() => paid.reduce((sum, room) => sum + room.amount, 0), [paid]);

  function markPaid(roomId: string) {
    setPaidRooms((current) => [...current, roomId]);
    setMessage(`Đã ghi nhận ${roomId} thanh toán tiền mặt.`);
  }

  return (
    <MobileShell title="Thu tiền phòng" backHref="/chu-nha" active="payment">
      <div className="px-4 py-5">
        <div className="rounded-[28px] bg-gradient-to-br from-zalo to-[#43a4ff] p-5 text-white">
          <div className="flex items-center justify-between"><span className="text-sm text-blue-100">Kỳ tháng 12/2026</span><Icon name="wallet" className="h-6 w-6" /></div>
          <strong className="mt-2 block text-3xl">{formatVnd(totalCollected)}</strong>
          <p className="mt-1 text-sm text-blue-100">Đã thu {paid.length}/8 phòng cho thuê</p>
          <div className="mt-4 h-2 overflow-hidden rounded-full bg-white/20"><div className="h-full rounded-full bg-white" style={{ width: `${Math.min(100, paid.length / 8 * 100)}%` }} /></div>
        </div>

        <div className="hide-scrollbar mt-5 flex gap-2 overflow-x-auto pb-1">
          {([['unpaid', `Chưa thu (${unpaid.length})`], ['paid', `Đã thu (${paid.length})`], ['waiting', 'Chờ khớp (1)']] as [Tab, string][]).map(([key, label]) => (
            <button key={key} onClick={() => { setTab(key); setMessage(""); }} className={`min-h-11 shrink-0 rounded-full px-4 text-sm font-semibold ${tab === key ? "bg-zalo text-white" : "border border-slate-200 bg-white text-slate-600"}`}>{label}</button>
          ))}
        </div>

        {message ? <div role="status" className="mt-4 flex items-center gap-2 rounded-2xl bg-emerald-50 p-4 text-sm font-semibold text-emerald-700"><Icon name="check-circle" className="h-5 w-5" />{message}</div> : null}

        <section className="mt-5">
          <SectionTitle title={tab === "waiting" ? "Giao dịch cần kiểm tra" : tab === "paid" ? "Phòng đã thu" : "Phòng cần thu"} />
          {tab === "waiting" ? (
            <div className="card-shadow rounded-2xl bg-white p-4">
              <div className="flex items-start gap-3"><span className="grid h-12 w-12 place-items-center rounded-2xl bg-amber-50 text-amber-600"><Icon name="bank" className="h-6 w-6" /></span><div className="flex-1"><strong className="block">+ {formatVnd(1_994_000)}</strong><span className="text-sm text-slate-500">Nội dung: NGOC TIEN NHA T12</span></div><StatusPill tone="amber">Chưa khớp</StatusPill></div>
              <Button className="mt-4 w-full" variant="secondary">Gán cho phòng P5</Button>
            </div>
          ) : (
            <div className="space-y-3">
              {visible.length === 0 ? <div className="rounded-2xl bg-white p-8 text-center text-slate-500"><Icon name="check-circle" className="mx-auto mb-3 h-10 w-10 text-emerald-500" />Không còn phòng cần thu.</div> : visible.map((room) => (
                <article key={room.id} className="card-shadow rounded-2xl bg-white p-4">
                  <div className="flex items-start gap-3"><span className={`grid h-12 w-12 shrink-0 place-items-center rounded-2xl font-bold ${tab === "paid" ? "bg-emerald-50 text-emerald-600" : "bg-blue-50 text-zalo"}`}>{room.id}</span><div className="min-w-0 flex-1"><strong className="block text-base">{room.tenant}</strong><span className="text-sm text-slate-500">{room.people} người · {formatVnd(room.amount)}</span></div><StatusPill tone={tab === "paid" ? "green" : room.status === "late" ? "amber" : "red"}>{tab === "paid" ? "Đã thu" : room.status === "late" ? "Trễ 3 ngày" : "Chưa đóng"}</StatusPill></div>
                  {tab === "unpaid" ? <div className="mt-4 grid grid-cols-2 gap-3"><Button variant="secondary" onClick={() => setMessage(`Đã mô phỏng gửi nhắc nợ ${room.id} qua Zalo.`)}><Icon name="send" className="h-4 w-4" />Nhắc Zalo</Button><Button onClick={() => markPaid(room.id)}><Icon name="check" className="h-4 w-4" />Đã thu</Button></div> : null}
                </article>
              ))}
            </div>
          )}
        </section>
      </div>
    </MobileShell>
  );
}
