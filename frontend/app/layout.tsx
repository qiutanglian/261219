import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Worldline — Global News",
  description: "Discover and translate global news.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="zh-TW">
      <body>{children}</body>
    </html>
  );
}
