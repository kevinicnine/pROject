"use client";

import Link from "next/link";
import { useState } from "react";
import { User, KeyRound, ShieldAlert } from "lucide-react";
import { api, BASE_URL } from "../../lib/api";
import { setToken } from "../../lib/auth";

export default function LoginPage({
  searchParams
}: {
  searchParams?: { next?: string };
}) {
  const [account, setAccount] = useState("");
  const [password, setPassword] = useState("");
  const [captcha, setCaptcha] = useState("");
  const [captchaSrc, setCaptchaSrc] = useState(
    `${BASE_URL}/auth/captcha?ts=${Date.now()}`
  );
  const [loading, setLoading] = useState(false);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await api.post("/auth/login", {
        email: account,
        password,
        captcha
      });
      const token = res.data?.access_token || res.data?.token;
      if (!token) {
        alert("登入成功但未取得 token，請確認後端回傳欄位");
        return;
      }
      setToken(token);
      location.href = searchParams?.next || "/itinerary";
    } catch (error) {
      console.error(error);
      alert("登入失敗，請確認帳號、密碼與驗證碼");
      setCaptcha("");
      setCaptchaSrc(`${BASE_URL}/auth/captcha?ts=${Date.now()}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col gap-8">
      <h1 className="text-4xl font-semibold text-center tracking-wide">
        歡迎登入！
      </h1>
      <form className="space-y-7" onSubmit={onSubmit}>
        <div className="space-y-3">
          <label className="block text-base font-medium text-text-primary">
            帳號
          </label>
          <div className="relative">
            <User className="absolute left-4 top-1/2 -translate-y-1/2 h-5 w-5 text-brand-600/80" />
            <input
              className="w-full rounded-full bg-white border-0 pl-12 pr-4 py-3 text-base shadow-[0_6px_12px_rgba(59,130,246,0.18)] focus:outline-none focus:ring-2 focus:ring-[#6BAEFF]"
              value={account}
              onChange={(e) => setAccount(e.target.value)}
              placeholder="輸入帳號或 Email"
              type="email"
              required
            />
          </div>
        </div>
        <div className="space-y-3">
          <label className="block text-base font-medium text-text-primary">
            密碼
          </label>
          <div className="relative">
            <KeyRound className="absolute left-4 top-1/2 -translate-y-1/2 h-5 w-5 text-brand-600/80" />
            <input
              className="w-full rounded-full bg-white border-0 pl-12 pr-4 py-3 text-base shadow-[0_6px_12px_rgba(59,130,246,0.18)] focus:outline-none focus:ring-2 focus:ring-[#6BAEFF]"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              type="password"
              placeholder="輸入密碼"
              required
            />
          </div>
        </div>
        <div className="space-y-3">
          <label className="block text-base font-medium text-text-primary">
            驗證碼
          </label>
          <div className="flex items-center gap-3">
            <div className="relative flex-1">
              <ShieldAlert className="absolute left-4 top-1/2 -translate-y-1/2 h-5 w-5 text-brand-600/80" />
              <input
                className="w-full rounded-full bg-white border-0 pl-12 pr-4 py-3 text-base shadow-[0_6px_12px_rgba(59,130,246,0.18)] focus:outline-none focus:ring-2 focus:ring-[#6BAEFF]"
                value={captcha}
                onChange={(e) => setCaptcha(e.target.value)}
                placeholder="輸入圖片上的文字"
                required
              />
            </div>
            <button
              type="button"
              onClick={() =>
                setCaptchaSrc(`${BASE_URL}/auth/captcha?ts=${Date.now()}`)
              }
              className="h-[52px] w-[120px] rounded-2xl bg-white shadow-[0_6px_12px_rgba(59,130,246,0.18)] border border-transparent overflow-hidden hover:ring-2 hover:ring-[#6BAEFF]"
            >
              <img
                src={captchaSrc}
                alt="captcha"
                className="h-full w-full object-cover"
              />
            </button>
          </div>
        </div>
        <button
          type="submit"
          className="w-full rounded-full bg-[#A6CFFF] text-lg font-semibold text-[#0F172A] py-3 shadow-[0_12px_20px_rgba(59,130,246,0.28)] hover:-translate-y-[1px] active:translate-y-0 transition-transform"
          disabled={loading}
        >
          {loading ? "登入中..." : "Log In"}
        </button>
      </form>
      <p className="text-center text-base text-text-primary">
        沒有帳戶？{" "}
        <Link href="/register" className="font-semibold underline">
          點此註冊
        </Link>
      </p>
    </div>
  );
}
