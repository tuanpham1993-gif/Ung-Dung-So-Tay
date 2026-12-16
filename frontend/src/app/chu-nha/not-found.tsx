// 404 trong khu chủ nhà: giữ thanh đầu trang, nút về trang chủ nhà.
import { NotFoundView } from "@/components/NotFoundView";

export default function NotFound() {
  return <NotFoundView homeHref="/chu-nha" homeLabel="Về trang chủ nhà" />;
}
