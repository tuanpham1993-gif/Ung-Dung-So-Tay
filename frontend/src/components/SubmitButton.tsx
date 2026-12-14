// Nút gửi biểu mẫu: cao ≥ 44px, báo đang xử lý để người dùng không bấm hai lần.
import type { ReactNode } from "react";

export function SubmitButton({ pending, children }: { pending: boolean; children: ReactNode }) {
  return (
    <button
      type="submit"
      disabled={pending}
      className="min-h-11 rounded-lg bg-teal-700 px-4 py-3 text-base font-medium text-white disabled:opacity-60"
    >
      {pending ? "Đang xử lý..." : children}
    </button>
  );
}
