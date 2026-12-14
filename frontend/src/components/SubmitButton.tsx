// Nút gửi biểu mẫu (CSS: src/styles/buttons.css): cao ≥ 44px, báo đang xử lý để người dùng không bấm hai lần.
import type { ReactNode } from "react";

export function SubmitButton({ pending, children }: { pending: boolean; children: ReactNode }) {
  return (
    <button
      type="submit"
      disabled={pending}
      className="btn btn-primary"
    >
      {pending ? "Đang xử lý..." : children}
    </button>
  );
}
