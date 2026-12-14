// Trang quản trị hệ thống (SRS 3.8, FR-ADM-01..10). Phụ trách: Lợi.
// BẢN DEMO: dữ liệu mẫu trong src/features/admin/mock-data.ts, chưa gọi API, chưa kiểm tra quyền.
import type { ReactNode } from "react";

import { AdminNav } from "@/features/admin/components/AdminNav";
import { AdminStoreProvider } from "@/features/admin/store";

export default function AdminLayout({ children }: { children: ReactNode }) {
  return (
    <AdminStoreProvider>
      <div className="min-h-screen flex-1 bg-gray-50 text-gray-900">
        <div className="bg-amber-100 px-4 py-2 text-center text-sm text-amber-900">
          Bản demo – dữ liệu mẫu, thao tác chỉ lưu tạm trong trình duyệt
        </div>
        <div className="mx-auto flex max-w-6xl flex-col gap-4 p-4 md:flex-row md:gap-6 md:p-6">
          <aside className="md:w-56 md:shrink-0">
            <div className="mb-3 text-lg font-bold text-teal-800">Quản trị Sổ tay</div>
            <AdminNav />
          </aside>
          <main className="min-w-0 flex-1">{children}</main>
        </div>
      </div>
    </AdminStoreProvider>
  );
}
