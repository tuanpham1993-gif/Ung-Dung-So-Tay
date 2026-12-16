// Sổ chi tiêu của hộ (FR-EXP-01..04). Chưa có API thật nên trả 404 (AGENTS.md mục Giao diện); làm thật ở F04.
import { notFound } from "next/navigation";

export default function Page() {
  notFound();
}
