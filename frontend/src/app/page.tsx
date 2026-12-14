import Link from "next/link";

export default function Home() {
  return (
    <main className="mx-auto flex w-full max-w-md flex-1 flex-col justify-center gap-4 p-6">
      <h1 className="text-2xl font-bold">Sổ tay tài chính gia đình</h1>
      <Link href="/dang-nhap" className="min-h-11 rounded-lg bg-teal-700 px-4 py-3 text-center text-white">
        Đăng nhập
      </Link>
    </main>
  );
}
