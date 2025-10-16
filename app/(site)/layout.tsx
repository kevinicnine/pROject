import Link from "next/link";

export default function SiteLayout({
  children
}: {
  children: React.ReactNode;
}) {
  return (
    <div>
      <header className="border-b bg-white">
        <nav className="container h-14 flex items-center justify-between">
          <Link href="/" className="font-semibold">
            Smart Travel
          </Link>
          <div className="flex items-center gap-2">
            <Link className="btn" href="/itinerary">
              行程
            </Link>
            <Link className="btn" href="/login">
              登入
            </Link>
          </div>
        </nav>
      </header>
      <main className="container py-8">{children}</main>
    </div>
  );
}
