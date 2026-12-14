"use client";

import { useState } from "react";
import { MobileShell, SectionTitle, StatusPill } from "@/components/mobile-shell";
import { Button } from "@/components/ui/button";
import { Icon } from "@/components/ui/icons";
import { formatVnd } from "@/lib/money";

const plans = [
  { key: "basic", name: "Cơ bản", price: 0, description: "Quản lý tối đa 5 phòng", features: ["Tạo hóa đơn thủ công", "Theo dõi đã thu"] },
  { key: "plus", name: "Nhà trọ Plus", price: 99_000, description: "Đủ dùng cho nhà đang vận hành", features: ["Không giới hạn phòng", "VietQR và tự khớp", "Nhắc nợ tự động"] },
];

export function SubscriptionDemo() {
  const [selected, setSelected] = useState("plus");
  const [renewed, setRenewed] = useState(false);
  return (
    <MobileShell title="Gói sử dụng" backHref="/chu-nha" active="package">
      <div className="px-4 py-5">
        <div className="rounded-[28px] bg-gradient-to-br from-[#171f33] to-[#304565] p-5 text-white">
          <div className="flex items-center justify-between"><StatusPill tone="blue">Đang dùng thử</StatusPill><Icon name="sparkles" className="h-6 w-6 text-amber-300" /></div>
          <h2 className="mt-5 text-2xl font-bold">Nhà trọ Plus</h2><p className="mt-1 text-sm text-slate-300">Còn 18 ngày dùng thử miễn phí</p>
          <div className="mt-4 h-2 overflow-hidden rounded-full bg-white/15"><div className="h-full w-[40%] rounded-full bg-zalo" /></div>
        </div>
        <section className="mt-6"><SectionTitle title="Chọn gói phù hợp" /><div className="space-y-3">{plans.map((plan) => <button type="button" key={plan.key} onClick={() => setSelected(plan.key)} className={`w-full rounded-2xl border-2 bg-white p-4 text-left card-shadow ${selected === plan.key ? "border-zalo" : "border-transparent"}`}><div className="flex items-start justify-between gap-3"><div><strong className="text-lg">{plan.name}</strong><p className="mt-1 text-sm text-slate-500">{plan.description}</p></div><span className={`grid h-6 w-6 place-items-center rounded-full border-2 ${selected === plan.key ? "border-zalo bg-zalo text-white" : "border-slate-300"}`}>{selected === plan.key ? <Icon name="check" className="h-4 w-4" /> : null}</span></div><strong className="mt-4 block text-xl text-zalo">{plan.price ? `${formatVnd(plan.price)}/tháng` : "Miễn phí"}</strong><ul className="mt-3 space-y-2">{plan.features.map((feature) => <li key={feature} className="flex items-center gap-2 text-sm text-slate-600"><Icon name="check-circle" className="h-4 w-4 text-emerald-500" />{feature}</li>)}</ul></button>)}</div></section>
        {renewed ? <div role="status" className="mt-4 flex items-center gap-2 rounded-2xl bg-emerald-50 p-4 text-sm font-semibold text-emerald-700"><Icon name="check-circle" className="h-5 w-5" />Đã mô phỏng đăng ký gói thành công.</div> : null}
        <Button className="mt-6 w-full" onClick={() => setRenewed(true)}>{selected === "plus" ? "Dùng gói Plus" : "Chuyển về gói Cơ bản"}</Button>
      </div>
    </MobileShell>
  );
}
