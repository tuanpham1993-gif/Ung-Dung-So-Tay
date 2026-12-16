// 404 cho địa chỉ không có (F13). Gửi kèm mọi trang nên giữ là Server Component, không import Client Component.
import { NotFoundView } from "@/components/NotFoundView";

export default function NotFound() {
  return <NotFoundView homeHref="/" homeLabel="Về trang đầu" />;
}
