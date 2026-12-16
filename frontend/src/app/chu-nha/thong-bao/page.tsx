// Nhắc nợ, thông báo. Chưa có API thật nên trả 404 (AGENTS.md mục Giao diện); làm thật ở F10.
import { notFound } from "next/navigation";

export default function Page() {
  notFound();
}
