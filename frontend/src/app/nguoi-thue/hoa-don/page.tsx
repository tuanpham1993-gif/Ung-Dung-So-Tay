// Hóa đơn của người thuê. Chưa có API thật nên trả 404 (AGENTS.md mục Giao diện); làm thật ở F09.
import { notFound } from "next/navigation";

export default function Page() {
  notFound();
}
