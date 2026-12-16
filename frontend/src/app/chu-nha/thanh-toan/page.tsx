// Thu tiền, VietQR, đối soát (FR-PAY). Chưa có API thật nên trả 404 (AGENTS.md mục Giao diện); làm thật ở F08.
import { notFound } from "next/navigation";

export default function Page() {
  notFound();
}
