import type { Metadata } from "next";
import { DM_Sans, JetBrains_Mono, Outfit } from "next/font/google";
import { Suspense } from "react";

import { TooltipProvider } from "@/components/ui/tooltip";
import { AmbientBackground } from "@/components/layout/AmbientBackground";
import { cn } from "@/lib/utils";

import "./globals.css";

const dmSans = DM_Sans({
  subsets: ["latin"],
  variable: "--font-sans",
});

const outfit = Outfit({
  subsets: ["latin"],
  variable: "--font-heading",
});

const jetbrainsMono = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-mono",
});

export const metadata: Metadata = {
  title: "AI Detect — Text & Document Analysis",
  description:
    "Analyze text and documents for AI likelihood, cross-model signals, burstiness, and humanization patterns.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="en"
      className={cn("dark", dmSans.variable, outfit.variable, jetbrainsMono.variable)}
    >
      <body className="font-sans antialiased">
        <AmbientBackground />
        <TooltipProvider delay={200}>
          <div className="relative z-10">{children}</div>
        </TooltipProvider>
      </body>
    </html>
  );
}
