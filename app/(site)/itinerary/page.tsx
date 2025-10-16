"use client";

import { useEffect, useState } from "react";
import { api } from "../../lib/api";

type Slot = "morning" | "afternoon" | "evening";
type Item = { time: Slot; name: string; address?: string };

export default function ItineraryPage() {
  const [date, setDate] = useState<string>(
    new Date().toISOString().slice(0, 10)
  );
  const [items, setItems] = useState<Item[]>([]);

  useEffect(() => {
    (async () => {
      try {
        const res = await api.get(`/itinerary?date=${date}`);
        setItems(res.data?.items ?? []);
      } catch (e) {
        console.error(e);
        alert("讀取行程失敗，請確認是否已登入與後端端點");
      }
    })();
  }, [date]);

  const group: Record<Slot, Item[]> = {
    morning: [],
    afternoon: [],
    evening: []
  };
  items.forEach((it) => group[it.time].push(it));

  return (
    <div className="grid gap-4">
      <div className="card flex items-center gap-3">
        <label className="label m-0">日期</label>
        <input
          type="date"
          className="input w-auto"
          value={date}
          onChange={(e) => setDate(e.target.value)}
        />
      </div>
      <div className="grid md:grid-cols-3 gap-4">
        {(["morning", "afternoon", "evening"] as Slot[]).map((slot) => (
          <section key={slot} className="card">
            <h2 className="text-xl font-semibold mb-2">
              {slot === "morning"
                ? "早上"
                : slot === "afternoon"
                ? "下午"
                : "晚上"}
            </h2>
            <ul className="space-y-2">
              {(group[slot] || []).map((it, i) => (
                <li key={i} className="p-3 rounded-xl border">
                  {it.name}
                  {it.address ? ` · ${it.address}` : ""}
                </li>
              ))}
            </ul>
          </section>
        ))}
      </div>
    </div>
  );
}
