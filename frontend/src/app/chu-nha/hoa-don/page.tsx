// Hóa đơn tháng (FR-ROOM-04..06). Chưa có API thật nên trả 404 (AGENTS.md mục Giao diện); làm thật ở F07.
import { notFound } from "next/navigation";

export default function Page() {
  notFound();
}
