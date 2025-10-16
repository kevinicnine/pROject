import "./globals.css";

export const metadata = {
  title: "Smart Travel",
  description: "AI 導遊前端"
};

export default function RootLayout({
  children
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="zh-Hant">
      <body>{children}</body>
    </html>
  );
}
