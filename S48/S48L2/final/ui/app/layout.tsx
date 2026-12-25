import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";

export const metadata: Metadata = { title: "PaddyMaddy Invoice Review", description: "Human verification of AI-extracted invoices" };

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <header className="top">PaddyMaddy &middot; Accounts Payable &middot; Invoice review</header>
        <main className="shell">{children}</main>
      </body>
    </html>
  );
}
