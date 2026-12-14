"use client";
// Doanh thu theo tháng và theo gói (FR-ADM-09). Bản thật xuất Excel; bản demo tải CSV.
import { Button, Card, Stat } from "@/features/admin/components/ui";
import { DEMO_TODAY, PLAN_LABEL } from "@/features/admin/labels";
import { useAdmin } from "@/features/admin/store";
import { formatVnd } from "@/lib/money";

function lastMonths(n: number): string[] {
  const [y, m] = DEMO_TODAY.split("-").map(Number);
  return Array.from({ length: n }, (_, i) => {
    const d = new Date(Date.UTC(y, m - 1 - (n - 1 - i), 1));
    return d.toISOString().slice(0, 7);
  });
}

export default function RevenuePage() {
  const { payments } = useAdmin();
  const months = lastMonths(6);
  const byMonth = months.map((mo) => ({
    mo,
    tien_loi: payments.filter((p) => p.paidOn.startsWith(mo) && p.plan === "tien_loi").reduce((s, p) => s + p.amount, 0),
    nha_lon: payments.filter((p) => p.paidOn.startsWith(mo) && p.plan === "nha_lon").reduce((s, p) => s + p.amount, 0),
  }));
  const max = Math.max(1, ...byMonth.map((r) => r.tien_loi + r.nha_lon));
  const total = byMonth.reduce((s, r) => s + r.tien_loi + r.nha_lon, 0);

  const downloadCsv = () => {
    const lines = ["Thang,Tien loi,Nha lon,Tong", ...byMonth.map((r) => `${r.mo},${r.tien_loi},${r.nha_lon},${r.tien_loi + r.nha_lon}`)];
    const url = URL.createObjectURL(new Blob([lines.join("\n")], { type: "text/csv" }));
    const a = document.createElement("a");
    a.href = url;
    a.download = "doanh-thu-goi.csv";
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h1 className="text-2xl font-bold">Doanh thu gói</h1>
        <Button variant="secondary" onClick={downloadCsv}>Tải CSV (bản thật: Excel)</Button>
      </div>
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
        <Stat label="6 tháng gần nhất" value={formatVnd(total)} />
        <Stat label={PLAN_LABEL.tien_loi} value={formatVnd(byMonth.reduce((s, r) => s + r.tien_loi, 0))} />
        <Stat label={PLAN_LABEL.nha_lon} value={formatVnd(byMonth.reduce((s, r) => s + r.nha_lon, 0))} />
      </div>
      <Card title="Theo tháng">
        <div className="flex flex-col gap-3">
          {byMonth.map((r) => (
            <div key={r.mo} className="flex items-center gap-3">
              <div className="w-16 shrink-0 text-base text-gray-700">{r.mo.slice(5)}/{r.mo.slice(2, 4)}</div>
              <div className="flex h-7 flex-1 overflow-hidden rounded bg-gray-100">
                <div className="bg-teal-600" style={{ width: `${(r.tien_loi / max) * 100}%` }} title={`Tiện lợi ${formatVnd(r.tien_loi)}`} />
                <div className="bg-amber-500" style={{ width: `${(r.nha_lon / max) * 100}%` }} title={`Nhà lớn ${formatVnd(r.nha_lon)}`} />
              </div>
              <div className="w-28 shrink-0 text-right font-medium">{formatVnd(r.tien_loi + r.nha_lon)}</div>
            </div>
          ))}
        </div>
        <div className="mt-3 flex gap-4 text-sm text-gray-600">
          <span><span className="mr-1 inline-block h-3 w-3 rounded-sm bg-teal-600" />Tiện lợi</span>
          <span><span className="mr-1 inline-block h-3 w-3 rounded-sm bg-amber-500" />Nhà lớn</span>
        </div>
      </Card>
    </div>
  );
}
