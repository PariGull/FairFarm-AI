import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "FairFarm AI — Understand your farm finances", description: "A simple way for farmers to track farm income, expenses and profit." };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) { return <html lang="en"><body>{children}</body></html>; }
