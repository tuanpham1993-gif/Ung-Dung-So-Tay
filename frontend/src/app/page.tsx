import Link from "next/link";

const FEATURES = [
  { icon: "🏠", title: "Tiền phòng rõ ràng", text: "Hóa đơn điện, nước, phòng mỗi tháng gọn gàng, dễ đối chiếu." },
  { icon: "📲", title: "Thu tiền bằng mã QR", text: "Người thuê quét mã VietQR, tiền về là ghi nhận ngay." },
  { icon: "👨‍👩‍👧", title: "Cả nhà cùng xem", text: "Cấp tài khoản cho người nhà, mỗi người chỉ thấy phần của mình." },
];

export default function Home() {
  return (
    <main className="flex flex-1 flex-col bg-gradient-to-b from-teal-50 via-white to-white">
      <div className="mx-auto flex w-full max-w-md flex-1 flex-col justify-center gap-8 px-6 py-12">
        <header className="flex flex-col items-center gap-4 text-center">
          <span
            aria-hidden
            className="flex size-20 items-center justify-center rounded-3xl bg-teal-700 text-4xl shadow-lg shadow-teal-700/25"
          >
            📒
          </span>
          <h1 className="text-3xl font-bold leading-tight text-teal-900">Sổ tay tài chính gia đình</h1>
          <p className="text-lg text-gray-700">Quản lý tiền phòng trọ và chi tiêu của gia đình, đơn giản và minh bạch.</p>
        </header>

        <Link
          href="/dang-nhap"
          className="flex min-h-14 items-center justify-center rounded-xl bg-teal-700 px-6 text-lg font-semibold text-white shadow-md transition hover:bg-teal-800 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-teal-700"
        >
          Đăng nhập
        </Link>
        <Link
          href="/dang-ky"
          className="flex min-h-14 items-center justify-center rounded-xl border-2 border-teal-700 px-6 text-lg font-semibold text-teal-700 transition hover:bg-teal-50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-teal-700"
        >
          Đăng ký cho chủ nhà
        </Link>

        <ul className="flex flex-col gap-3">
          {FEATURES.map((f) => (
            <li key={f.title} className="flex gap-4 rounded-2xl border border-teal-100 bg-white p-4 shadow-sm">
              <span aria-hidden className="flex size-12 shrink-0 items-center justify-center rounded-xl bg-teal-50 text-2xl">
                {f.icon}
              </span>
              <div>
                <p className="text-base font-semibold text-gray-900">{f.title}</p>
                <p className="text-base text-gray-600">{f.text}</p>
              </div>
            </li>
          ))}
        </ul>
      </div>
    </main>
  );
}
