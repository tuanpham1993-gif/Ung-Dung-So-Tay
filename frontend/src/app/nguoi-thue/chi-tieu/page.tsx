// Sổ chi tiêu riêng của người thuê (FR-TEN-01). Chưa có API thật nên trả 404 (AGENTS.md mục Giao diện); làm thật ở F04.
import { notFound } from "next/navigation";

export default function Page() {
  notFound();
}
