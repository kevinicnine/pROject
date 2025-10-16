import Link from "next/link";
import { ArrowLeft } from "lucide-react";

export default function AuthLayout({
  children
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="min-h-screen bg-[#DDE2F0] flex justify-center">
      <div className="w-full max-w-[420px] px-6 py-10 md:py-16">
        <Link
          href="/"
          className="inline-flex items-center gap-2 text-text-primary mb-8 hover:opacity-80 transition-opacity"
        >
          <ArrowLeft className="h-5 w-5" />
          <span className="text-sm">返回</span>
        </Link>
        {children}
      </div>
    </div>
  );
}
