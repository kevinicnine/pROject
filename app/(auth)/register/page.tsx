"use client";

import Link from "next/link";
import { useState } from "react";
import { User, Mail, KeyRound } from "lucide-react";
import { api } from "../../lib/api";

export default function RegisterPage() {
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [loading, setLoading] = useState(false);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (password !== confirm) {
      alert("兩次密碼不一致");
      return;
    }
    setLoading(true);
    try {
      const res = await api.post("/auth/register", {
        username,
        email,
        password
      });
      if (res.data?.ok || res.status === 200 || res.status === 201) {
        alert("註冊成功，請前往登入");
        location.href = "/login";
      } else {
        alert("註冊完成，但回應格式非預期，請檢查後端");
      }
    } catch (error) {
      console.error(error);
      alert("註冊失敗，帳號或 Email 可能已存在");
    } finally {
      setLoading(false);
    }
  };

  const inputClass =
    "w-full rounded-full bg-white border-0 pl-12 pr-4 py-3 text-base shadow-[0_6px_12px_rgba(59,130,246,0.18)] focus:outline-none focus:ring-2 focus:ring-[#6BAEFF]";

  return (
    <div className="flex flex-col gap-8">
      <h1 className="text-4xl font-semibold text-center tracking-wide">
        建立新帳戶
      </h1>
      <form className="space-y-7" onSubmit={onSubmit}>
        <div className="space-y-3">
          <label className="block text-base font-medium text-text-primary">
            使用者名稱
          </label>
          <div className="relative">
            <User className="absolute left-4 top-1/2 -translate-y-1/2 h-5 w-5 text-brand-600/80" />
            <input
              className={inputClass}
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="輸入暱稱"
              required
            />
          </div>
        </div>
        <div className="space-y-3">
          <label className="block text-base font-medium text-text-primary">
            Email
          </label>
          <div className="relative">
            <Mail className="absolute left-4 top-1/2 -translate-y-1/2 h-5 w-5 text-brand-600/80" />
            <input
              className={inputClass}
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="輸入電子信箱"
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
              className={inputClass}
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="設定密碼"
              required
            />
          </div>
        </div>
        <div className="space-y-3">
          <label className="block text-base font-medium text-text-primary">
            再次輸入密碼
          </label>
          <div className="relative">
            <KeyRound className="absolute left-4 top-1/2 -translate-y-1/2 h-5 w-5 text-brand-600/80" />
            <input
              className={inputClass}
              type="password"
              value={confirm}
              onChange={(e) => setConfirm(e.target.value)}
              placeholder="確認密碼"
              required
            />
          </div>
        </div>
        <button
          type="submit"
          className="w-full rounded-full bg-[#A6CFFF] text-lg font-semibold text-[#0F172A] py-3 shadow-[0_12px_20px_rgba(59,130,246,0.28)] hover:-translate-y-[1px] active:translate-y-0 transition-transform"
          disabled={loading}
        >
          {loading ? "建立中..." : "註冊"}
        </button>
      </form>
      <p className="text-center text-base text-text-primary">
        已有帳號？{" "}
        <Link href="/login" className="font-semibold underline">
          返回登入
        </Link>
      </p>
    </div>
  );
}
