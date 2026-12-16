// Nhập chỉ số đồng hồ (FR-ROOM-03). Chưa có API thật nên trả 404 (AGENTS.md mục Giao diện); làm thật ở F07.
import { notFound } from "next/navigation";

export default function Page() {
  notFound();
}
