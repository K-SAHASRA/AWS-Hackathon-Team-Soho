import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Posture Monitor - AI Wellness Coach",
  description: "Real-time posture monitoring and wellness coaching powered by AI",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="h-full">
      <body className="antialiased h-full">
        {children}
      </body>
    </html>
  );
}

