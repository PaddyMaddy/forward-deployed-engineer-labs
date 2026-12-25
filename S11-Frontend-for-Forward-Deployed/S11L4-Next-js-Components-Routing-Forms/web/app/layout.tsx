import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = { title: "PaddyMaddy Service Desk", description: "Practice front end for the tickets API (sample data)" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-slate-50 text-slate-900 antialiased">
        <header className="border-b bg-white">
          <nav className="mx-auto flex max-w-6xl items-center gap-6 px-4 py-3">
            <Link href="/" className="font-semibold text-brand">PaddyMaddy Service Desk</Link>
            <Link href="/tickets" className="text-sm hover:underline">Tickets</Link>
            <Link href="/tickets/new" className="ml-auto rounded-md bg-brand px-3 py-1.5 text-sm font-medium text-white">New ticket</Link>
          </nav>
        </header>
        <main className="mx-auto max-w-6xl px-4 py-6">{children}</main>
      </body>
    </html>
  );
}
