import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";

export const metadata: Metadata = { title: "PaddyMaddy Claims", description: "Auto claims work queue" };

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <header className="top">PaddyMaddy &middot; Auto claims</header>
        <main className="shell">{children}</main>
      </body>
    </html>
  );
}
