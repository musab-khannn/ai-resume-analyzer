import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI Resume Analyzer",
  description: "Match your resume against any job description and see what to improve.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <header className="topbar">
          <span className="logo">📄 AI Resume Analyzer</span>
        </header>
        <main className="container">{children}</main>
      </body>
    </html>
  );
}
