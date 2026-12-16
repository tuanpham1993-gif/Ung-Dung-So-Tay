// Nút quay lại về trang cha, cao ≥ 44px (NFR-03). Dùng cho mọi trang con chưa có thanh tiêu đề riêng.
// Về một đường dẫn cố định (không dùng history) để luôn đúng kể cả khi mở thẳng trang hoặc tải lại.
import Link from "next/link";

import { Icon } from "@/components/ui/icons";

export function BackButton({ href, label = "Quay lại" }: { href: string; label?: string }) {
  return (
    <Link href={href} className="back-btn">
      <Icon name="arrow-left" className="h-5 w-5" />
      {label}
    </Link>
  );
}
