import type { Metadata, Viewport } from "next";
import { Be_Vietnam_Pro } from "next/font/google";
import { PwaRegister } from "@/components/pwa-register";
import "@/styles/index.css";

const font = Be_Vietnam_Pro({
  subsets: ["vietnamese", "latin"],
  weight: ["400", "500", "700"],
});

export const metadata: Metadata = {
  title: "Sổ tay Nhà mình",
  description: "Quản lý tiền phòng trọ và chi tiêu gia đình",
  manifest: "/manifest.webmanifest",
  applicationName: "Sổ tay Nhà mình",
  icons: {
    icon: [
      { url: "/app-icon-192.png", sizes: "192x192", type: "image/png" },
      { url: "/app-icon-512.png", sizes: "512x512", type: "image/png" },
    ],
    apple: [{ url: "/apple-touch-icon.png", sizes: "180x180", type: "image/png" }],
  },
  appleWebApp: {
    capable: true,
    statusBarStyle: "default",
    title: "Nhà mình",
  },
  formatDetection: { telephone: false },
};

export const viewport: Viewport = {
  themeColor: "#0068ff",
  colorScheme: "light",
  width: "device-width",
  initialScale: 1,
  viewportFit: "cover",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="vi" className="h-full antialiased">
      <body className={`${font.className} min-h-full text-base`}>
        <PwaRegister />
        {children}
      </body>
    </html>
  );
}
