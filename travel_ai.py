import streamlit as st
import pandas as pd
import joblib

st.title("🧳 AI 旅遊風格分析器")
st.write("請回答以下 10 題問題，AI 將自動分析你的旅遊風格類型，並推薦行程風格！")

q_options = {
    "Q1_預算": ["希望高CP值，便宜又好玩", "只要品質好，預算不是問題", "能省則省，只要能放鬆就好"],
    "Q2_節奏": ["每天跑很多點，安排緊湊最好", "每天3～4個點剛剛好", "喜歡自由彈性、行程越少越好"],
    "Q3_轉乘": ["非常願意，只要能玩好玩的點", "盡量少轉車，單一路線比較好", "完全不想轉車，交通太複雜會放棄"],
    "Q4_走路": ["可以多走路，只要值得", "可以走一點，但希望要有交通工具", "不想走太多，希望很方便"],
    "Q5_人潮": ["可以接受，只要值得就去排隊", "人太多會考慮放棄或改其他點", "完全無法接受人擠人，寧願不去"],
    "Q6_夜市": ["非常熱愛，夜市是旅遊重點", "可以吃，但不是必要", "不太喜歡街邊小吃"],
    "Q7_自然": ["非常喜歡，能親近自然最好", "視情況，看有什麼特別的", "不太想走太多或曬太陽"],
    "Q8_文化": ["非常喜歡這類知性的行程", "有時間會排，沒特別偏好", "不太喜歡這種景點，容易無聊"],
    "Q9_購物": ["百貨、Outlet 一定要去", "有順路會逛一下", "幾乎不會特別購物"],
    "Q10_拍照": ["非常喜歡，拍照很重要", "還可以，不是重點", "拍不拍照無所謂"]
}

answers = {}
for q, opts in q_options.items():
    answers[q] = st.selectbox(q.replace("_", "."), opts)

cluster_map = {
    0: ("自由探索型旅人", "偏好自由彈性、不喜人潮，適合悠閒購物與拍照行程"),
    1: ("中庸彈性型旅人", "偏好適中節奏、避免轉車，適合規劃平衡型行程"),
    2: ("文化深度型旅人", "偏好文化自然景點，適合古蹟與在地探索行程"),
    3: ("輕裝戶外型旅人", "偏好戶外拍照、願意轉車走路，適合景點串聯探索")
}

if st.button("✨ 開始分析我的旅遊風格"):
    input_df = pd.DataFrame([answers])
    model_package = joblib.load("user_style_kmeans_model.joblib")
    encoder = model_package["encoder"]
    model = model_package["model"]
    X_encoded = encoder.transform(input_df)
    cluster = model.predict(X_encoded)[0]
    style, desc = cluster_map.get(cluster, ("未知風格", "找不到對應描述"))
    st.success(f"你屬於：🎯【{style}】")
    st.write(f"👉 建議：{desc}")
