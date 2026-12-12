import type { ReactNode } from "react";
import "./look.css";

export const metadata = { title: "Habit tracker" };

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
