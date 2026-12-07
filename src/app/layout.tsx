import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";
import Navbar from "@/components/layout/Navbar";
import Footer from "@/components/layout/Footer";
import { ThemeProvider } from "@/components/providers/ThemeProvider";
import { THEME_INIT_SCRIPT } from "@/lib/theme";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: {
    default: "DiNalar.Aquaria | Sistem Pakar Akuarium Air Tawar",
    template: "%s | DiNalar.Aquaria",
  },
  description:
    "Intelligent Knowledge-Based Reasoning System untuk ekosistem akuarium air tawar berbasis Forward Chaining Pellet SWRL & Backward Chaining yang ramah pemula.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="id"
      suppressHydrationWarning
      className={`${geistSans.variable} ${geistMono.variable} h-full antialiased scroll-smooth`}
    >
      <head>
        <script dangerouslySetInnerHTML={{ __html: THEME_INIT_SCRIPT }} />
      </head>
      <body className="min-h-full flex flex-col bg-background text-foreground selection:bg-accent selection:text-accent-foreground relative overflow-x-hidden">
        <ThemeProvider>
          {/* Ambient Freshwater Decorative Blobs */}
          <div
            className="pointer-events-none fixed inset-0 z-0 overflow-hidden"
            aria-hidden="true"
          >
            <div className="absolute -top-24 -left-24 w-96 h-96 rounded-full bg-accent/10 dark:bg-accent/6 blur-3xl animate-float-slow" />
            <div
              className="absolute top-1/3 -right-32 w-[28rem] h-[28rem] rounded-full bg-primary/8 dark:bg-primary/6 blur-3xl animate-float-slow"
              style={{ animationDelay: "3s" }}
            />
          </div>

          <Navbar />

          <main className="relative z-10 flex-1 flex flex-col">
            {children}
          </main>

          <Footer />
        </ThemeProvider>
      </body>
    </html>
  );
}