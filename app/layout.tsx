import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Zippto Night Owl | Operations Intelligence",
  description: "Night operations economics and free-delivery experiment dashboard."
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
