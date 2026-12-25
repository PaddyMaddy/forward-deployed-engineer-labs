import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = { title: "PaddyMaddy Assistant", description: "Assistant web app connected to the backend API (sample)" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-slate-50 text-slate-900 antialiased">
        <header className="border-b bg-white">
          <nav className="mx-auto flex max-w-4xl gap-6 px-4 py-3">
            <Link href="/" className="font-semibold text-brand">PaddyMaddy Assistant</Link>
            <Link href="/tickets" className="text-sm hover:underline">Tickets</Link>
          </nav>
        </header>
        <main className="mx-auto max-w-4xl px-4 py-6">{children}</main>
      </body>
    </html>
  );
}
