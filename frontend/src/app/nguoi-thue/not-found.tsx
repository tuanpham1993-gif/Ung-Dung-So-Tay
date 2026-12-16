// 404 trong khu người thuê: giữ thanh đầu trang, nút về trang của tôi.
import { NotFoundView } from "@/components/NotFoundView";

export default function NotFound() {
  return <NotFoundView homeHref="/nguoi-thue" homeLabel="Về trang của tôi" />;
}
