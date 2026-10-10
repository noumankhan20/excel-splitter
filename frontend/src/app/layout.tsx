import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ExcelSplitter — Instant, Private Excel Dataset Partitioner",
  description: "Split massive Excel spreadsheets by any column in seconds. 100% private, offline, and open-source.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
