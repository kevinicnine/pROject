from __future__ import annotations

from rapidfuzz import fuzz


# ---------------------------------------------------------------------------
# 類別定義
# ---------------------------------------------------------------------------
# 每個條目代表一個使用者可選取的細分類，並列出對應的關鍵字。
# 關鍵字會用 partial_ratio 模糊比對（不分大小寫）。

CANDIDATE_CATEGORIES: dict[str, list[str]] = {
    # 自然景觀
    "natural_national_park": [
        "國家公園",
        "國家森林遊樂區",
        "national park",
        "國家步道",
        "自然保護區",
    ],
    "natural_lake_river": [
        "湖泊",
        "河川",
        "河流",
        "溪",
        "溪谷",
        "湖",
        "lake",
        "river",
    ],
    "natural_beach": [
        "海灘",
        "沙灘",
        "海水浴場",
        "海岸",
        "濱海",
        "beach",
        "coast",
    ],
    "natural_hot_spring": [
        "溫泉",
        "hot spring",
        "湯屋",
        "溫泉旅館",
        "溫泉區",
    ],
    "natural_waterfall": [
        "瀑布",
        "waterfall",
        "飛瀑",
        "級瀑",
    ],

    # 文化歷史
    "culture_heritage": [
        "古蹟",
        "文化資產",
        "歷史建築",
        "heritage",
        "老街",
        "古城",
    ],
    "culture_religion": [
        "寺廟",
        "廟",
        "宮",
        "教堂",
        "宗教",
        "church",
        "temple",
        "祠",
        "清真寺",
    ],
    "culture_creative_park": [
        "文創園區",
        "文創",
        "文化園區",
        "創意園區",
        "creative park",
    ],
    "culture_museum": [
        "博物館",
        "美術館",
        "museum",
        "art museum",
        "展覽館",
        "科學館",
    ],

    # 娛樂活動
    "leisure_amusement_park": [
        "遊樂園",
        "主題樂園",
        "樂園",
        "amusement park",
        "theme park",
    ],
    "leisure_night_market": [
        "夜市",
        "night market",
        "觀光夜市",
    ],
    "leisure_zoo": [
        "動物園",
        "野生動物園",
        "zoo",
    ],
    "leisure_aquarium": [
        "水族館",
        "aquarium",
        "海生館",
    ],
    "leisure_concert_hall": [
        "音樂廳",
        "演奏廳",
        "演藝廳",
        "concert hall",
        "music hall",
    ],
    "leisure_cinema": [
        "電影院",
        "戲院",
        "cinema",
        "movie theater",
    ],

    # 美食購物
    "food_restaurant": [
        "餐廳",
        "restaurant",
        "美食餐廳",
        "fine dining",
        "料理",
    ],
    "food_cafe": [
        "咖啡廳",
        "咖啡館",
        "cafe",
        "coffee",
        "手沖咖啡",
    ],
    "food_street_food": [
        "路邊攤",
        "小吃攤",
        "street food",
        "小吃",
        "攤販",
    ],
    "food_department_store": [
        "百貨公司",
        "百貨",
        "shopping mall",
        "購物中心",
        "mall",
    ],
    "food_craft_shop": [
        "手工藝品店",
        "工藝品店",
        "紀念品店",
        "souvenir",
        "craft shop",
    ],

    # 戶外活動
    "outdoor_water_sport": [
        "水上運動",
        "水上活動",
        "水域活動",
        "獨木舟",
        "划船",
        "SUP",
        "浮潛",
        "潛水",
        "水上摩托車",
    ],
    "outdoor_ball_sport": [
        "球類運動",
        "球場",
        "棒球場",
        "籃球場",
        "足球場",
        "網球場",
        "高爾夫",
        "golf",
        "球隊",
    ],
    "outdoor_farm": [
        "農場",
        "牧場",
        "farm",
        "休閒農場",
        "農業體驗",
    ],
    "outdoor_camping": [
        "露營",
        "營地",
        "露營區",
        "camping",
        "glamping",
        "紮營",
    ],
    "outdoor_cycling": [
        "自行車",
        "單車",
        "自行車道",
        "bike",
        "腳踏車",
        "騎行",
    ],
}


DEFAULT_DISPLAY_NAMES: dict[str, str] = {
    "natural_national_park": "國家公園",
    "natural_lake_river": "湖泊/河川",
    "natural_beach": "海灘",
    "natural_hot_spring": "溫泉",
    "natural_waterfall": "瀑布",
    "culture_heritage": "古蹟",
    "culture_religion": "宗教",
    "culture_creative_park": "文創園區",
    "culture_museum": "博物館",
    "leisure_amusement_park": "遊樂園",
    "leisure_night_market": "夜市",
    "leisure_zoo": "動物園",
    "leisure_aquarium": "水族館",
    "leisure_concert_hall": "音樂廳",
    "leisure_cinema": "電影院",
    "food_restaurant": "餐廳",
    "food_cafe": "咖啡廳",
    "food_street_food": "路邊攤",
    "food_department_store": "百貨公司",
    "food_craft_shop": "手工藝品店",
    "outdoor_water_sport": "水上運動",
    "outdoor_ball_sport": "球類運動",
    "outdoor_farm": "農場",
    "outdoor_camping": "露營",
    "outdoor_cycling": "自行車",
}


# ---------------------------------------------------------------------------
# 分類邏輯
# ---------------------------------------------------------------------------

def classify(name: str, tags: dict | None = None) -> list[tuple[str, float]]:
    """根據名稱 / tags 模糊匹配，返回 [(category_code, score), ...]"""
    if not name:
        return []

    texts: list[str] = [name]
    if tags:
        texts.extend(v for v in tags.values() if isinstance(v, str))

    joined = " ".join(texts).lower()
    results: list[tuple[str, float]] = []

    for code, keywords in CANDIDATE_CATEGORIES.items():
        score = max(fuzz.partial_ratio(joined, kw.lower()) for kw in keywords)
        score = score / 100.0
        if score >= 0.5:
            results.append((code, round(score, 3)))

    if not results:
        # 若完全沒有匹配，可視情況回傳空陣列或提供預設值。
        # 這裡選擇留空，方便後續再行處理。
        return []

    return results


def seed_categories() -> list[dict[str, str]]:
    return [
        {"code": code, "name": DEFAULT_DISPLAY_NAMES.get(code, code)}
        for code in CANDIDATE_CATEGORIES
    ]

