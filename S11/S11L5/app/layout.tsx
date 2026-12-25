import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = { title: "PaddyMaddy Console", description: "Session authentication practice app" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-slate-50 text-slate-900 antialiased">
        <main className="mx-auto max-w-3xl px-4 py-10">{children}</main>
      </body>
    </html>
  );
}
