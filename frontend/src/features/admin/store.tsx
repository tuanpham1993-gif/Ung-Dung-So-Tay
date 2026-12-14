"use client";
// Trạng thái demo dùng chung cho mọi trang quản trị (chỉ trong bộ nhớ, tải lại trang là mất).
// Khi có API thật: thay mỗi hàm bên dưới bằng lời gọi API tương ứng, giữ nguyên chữ ký hàm.
import { createContext, useContext, useState, type ReactNode } from "react";

import { addMonths, DEMO_TODAY, PLAN_LABEL } from "./labels";
import * as mock from "./mock-data";
import type { AdminLog, BankTransaction, Household, PlanCode, PlanPayment, PlanSettings } from "./types";

interface AdminStore {
  households: Household[];
  payments: PlanPayment[];
  transactions: BankTransaction[];
  settings: PlanSettings;
  logs: AdminLog[];
  activatePlan: (a: {
    householdId: string; plan: Exclude<PlanCode, "mien_phi">; months: number; amount: number;
    method: PlanPayment["method"]; reason: string;
  }) => void;
  resetOwnerPassword: (householdId: string, reason: string) => string;
  setAccountLocked: (householdId: string, locked: boolean, reason: string) => void;
  matchTransaction: (a: {
    transactionId: string; householdId: string; plan: Exclude<PlanCode, "mien_phi">; months: number; reason: string;
  }) => void;
  updateSettings: (next: PlanSettings, reason: string) => void;
}

const Ctx = createContext<AdminStore | null>(null);

let seq = 100;
const nextId = (prefix: string) => `${prefix}${++seq}`;
const nowIso = () => new Date().toISOString().slice(0, 19);

export function AdminStoreProvider({ children }: { children: ReactNode }) {
  const [households, setHouseholds] = useState(mock.households);
  const [payments, setPayments] = useState(mock.planPayments);
  const [transactions, setTransactions] = useState(mock.bankTransactions);
  const [settings, setSettings] = useState(mock.planSettings);
  const [logs, setLogs] = useState(mock.adminLogs);

  const log = (action: string, householdId: string | null, reason: string) =>
    setLogs((l) => [{ id: nextId("L"), at: nowIso(), actor: "Quản trị", action, householdId, reason }, ...l]);

  const extend: AdminStore["activatePlan"] = ({ householdId, plan, months, amount, method, reason }) => {
    setHouseholds((hs) =>
      hs.map((h) => {
        if (h.id !== householdId) return h;
        const base = h.status === "tra_phi" && h.expiresOn && h.expiresOn > DEMO_TODAY ? h.expiresOn : DEMO_TODAY;
        return { ...h, plan, status: "tra_phi", expiresOn: addMonths(base, months) };
      }),
    );
    setPayments((ps) => [
      { id: nextId("P"), householdId, paidOn: DEMO_TODAY, plan, months, amount, method, note: reason },
      ...ps,
    ]);
  };

  const store: AdminStore = {
    households, payments, transactions, settings, logs,
    activatePlan: (a) => {
      extend(a);
      log(`Kích hoạt tay gói ${PLAN_LABEL[a.plan]} ${a.months} tháng`, a.householdId, a.reason);
    },
    resetOwnerPassword: (householdId, reason) => {
      const bytes = crypto.getRandomValues(new Uint8Array(4));
      const temp = "Tam" + Array.from(bytes, (b) => (b % 10).toString()).join("") + "!";
      log("Đặt lại mật khẩu chủ nhà (bắt đổi ở lần đăng nhập sau)", householdId, reason);
      return temp;
    },
    setAccountLocked: (householdId, locked, reason) => {
      setHouseholds((hs) => hs.map((h) => (h.id === householdId ? { ...h, accountStatus: locked ? "bi_khoa" : "hoat_dong" } : h)));
      log(locked ? "Khóa tài khoản chủ nhà" : "Mở khóa tài khoản chủ nhà", householdId, reason);
    },
    matchTransaction: ({ transactionId, householdId, plan, months, reason }) => {
      const tx = transactions.find((t) => t.id === transactionId);
      if (!tx) return;
      setTransactions((ts) => ts.map((t) => (t.id === transactionId ? { ...t, matchedHouseholdId: householdId } : t)));
      extend({ householdId, plan, months, amount: tx.amount, method: "chuyen_khoan", reason });
      log(`Khớp tay giao dịch ${tx.content} → gói ${PLAN_LABEL[plan]} ${months} tháng`, householdId, reason);
    },
    updateSettings: (next, reason) => {
      setSettings(next);
      log("Sửa bảng giá gói / số ngày dùng thử, ân hạn", null, reason);
    },
  };

  return <Ctx.Provider value={store}>{children}</Ctx.Provider>;
}

export function useAdmin(): AdminStore {
  const s = useContext(Ctx);
  if (!s) throw new Error("useAdmin phải nằm trong AdminStoreProvider");
  return s;
}

export function priceOf(settings: PlanSettings, plan: Exclude<PlanCode, "mien_phi">, months: number): number {
  return settings.prices.find((p) => p.plan === plan && p.months === months)?.price ?? 0;
}
