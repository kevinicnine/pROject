"use client";

import { useState } from "react";
import { api } from "../../lib/api";

export default function HomePage() {
  const [city, setCity] = useState("台中市");
  const [days, setDays] = useState(2);
  const [people, setPeople] = useState(2);
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const handleRecommend = async () => {
    setLoading(true);
    try {
      const res = await api.post("/recommend", { city, days, people });
      setResult(res.data);
    } catch (e) {
      alert("串接失敗，請確認後端 URL");
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="grid md:grid-cols-2 gap-6">
      <section className="card">
        <h1 className="text-2xl font-semibold mb-4">智慧旅遊規劃</h1>
        <div className="grid gap-4">
          <div>
            <label className="label">城市</label>
            <select
              className="input"
              value={city}
              onChange={(e) => setCity(e.target.value)}
            >
              <option>台中市</option>
              <option>台北市</option>
              <option>台南市</option>
              <option>高雄市</option>
            </select>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="label">天數</label>
              <input
                className="input"
                type="number"
                min={1}
                max={7}
                value={days}
                onChange={(e) => setDays(parseInt(e.target.value || "0"))}
              />
            </div>
            <div>
              <label className="label">人數</label>
              <input
                className="input"
                type="number"
                min={1}
                max={10}
                value={people}
                onChange={(e) => setPeople(parseInt(e.target.value || "0"))}
              />
            </div>
          </div>
          <button className="btn" onClick={handleRecommend}>
            {loading ? "請稍候..." : "產生推薦"}
          </button>
          <p className="text-sm text-gray-500">呼叫 FastAPI：POST /recommend</p>
        </div>
      </section>

      <section className="card">
        <h2 className="text-xl font-semibold mb-2">預覽</h2>
        <pre className="text-sm bg-gray-100 rounded-xl p-4 overflow-auto min-h-[220px]">
{JSON.stringify(result, null, 2) || "等待結果..."}
        </pre>
      </section>
    </div>
  );
}
