// Xuất Excel, báo cáo năm (FR-REP-01..02). Chưa có API thật nên trả 404 (AGENTS.md mục Giao diện); làm thật ở F05.
import { notFound } from "next/navigation";

export default function Page() {
  notFound();
}
