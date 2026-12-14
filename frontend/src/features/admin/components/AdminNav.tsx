"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";

const ITEMS = [
  { href: "/quan-tri", label: "Tổng quan" },
  { href: "/quan-tri/ho", label: "Danh sách hộ" },
  { href: "/quan-tri/thanh-toan", label: "Đối soát tiền gói" },
  { href: "/quan-tri/doanh-thu", label: "Doanh thu" },
  { href: "/quan-tri/bang-gia", label: "Bảng giá gói" },
  { href: "/quan-tri/nhat-ky", label: "Nhật ký" },
];

export function AdminNav() {
  const path = usePathname();
  return (
    <nav className="flex gap-1 overflow-x-auto md:flex-col">
      {ITEMS.map((it) => {
        const active = it.href === "/quan-tri" ? path === it.href : path.startsWith(it.href);
        return (
          <Link
            key={it.href}
            href={it.href}
            className={`flex min-h-11 shrink-0 items-center rounded-lg px-3 text-base ${
              active ? "bg-teal-700 font-semibold text-white" : "text-gray-700 hover:bg-gray-100"
            }`}
          >
            {it.label}
          </Link>
        );
      })}
    </nav>
  );
}
