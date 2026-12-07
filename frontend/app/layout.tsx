import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "NepDocs",
  description: "Nepali tax and payroll regulation assistant",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="ne">
      <body>{children}</body>
    </html>
  );
}
