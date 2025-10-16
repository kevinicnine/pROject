from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Mapping, Sequence, Tuple
import re


# ---------------------------------------------------------------------------
# 關鍵字與分類定義
# ---------------------------------------------------------------------------

KeywordRule = Sequence[Tuple[str, float] | str]


DEFAULT_KEYWORD_RULES: Mapping[str, KeywordRule] = {
    # 自然景觀
    "natural_national_park": (
        "國家公園",
        "國家森林遊樂區",
        "自然保護區",
        "national park",
        "自然步道",
    ),
    "natural_lake_river": (
        "湖泊",
        "湖",
        "河川",
        "河流",
        "溪流",
        "溪",
        "瀑布源頭",
        "lake",
        "river",
    ),
    "natural_beach": (
        "海灘",
        "沙灘",
        "海岸",
        "濱海",
        "海水浴場",
        "beach",
        "coast",
    ),
    "natural_hot_spring": (
        "溫泉",
        "湯屋",
        "hot spring",
        "溫泉區",
    ),
    "natural_waterfall": (
        "瀑布",
        "飛瀑",
        "waterfall",
        "瀑景",
    ),

    # 文化歷史
    "culture_heritage": (
        "古蹟",
        "文化資產",
        "歷史建築",
        "heritage",
        "老街",
        "古城",
    ),
    "culture_religion": (
        "宗教",
        "寺廟",
        "廟",
        "宮",
        "教堂",
        "church",
        "temple",
        "祠",
        "清真寺",
    ),
    "culture_creative_park": (
        "文創園區",
        "文化園區",
        "創意園區",
        "creative park",
        "文創基地",
    ),
    "culture_museum": (
        "博物館",
        "美術館",
        "museum",
        "art museum",
        "展覽館",
        "科學館",
        "紀念館",
    ),

    # 娛樂活動
    "leisure_amusement_park": (
        "遊樂園",
        "主題樂園",
        "樂園",
        "amusement park",
        "theme park",
    ),
    "leisure_night_market": (
        "夜市",
        "觀光夜市",
        "night market",
    ),
    "leisure_zoo": (
        "動物園",
        "野生動物園",
        "zoo",
    ),
    "leisure_aquarium": (
        "水族館",
        "海生館",
        "aquarium",
    ),
    "leisure_concert_hall": (
        "音樂廳",
        "演奏廳",
        "concert hall",
        "音樂中心",
    ),
    "leisure_cinema": (
        "電影院",
        "影城",
        "戲院",
        "cinema",
        "movie theater",
    ),

    # 美食購物
    "food_restaurant": (
        "餐廳",
        "restaurant",
        "料理",
        "fine dining",
        "美食餐廳",
    ),
    "food_cafe": (
        "咖啡廳",
        "咖啡館",
        "咖啡",
        "cafe",
        "coffee",
    ),
    "food_street_food": (
        "路邊攤",
        "小吃攤",
        "street food",
        "小吃",
        "攤販",
        "市集攤",
    ),
    "food_department_store": (
        "百貨公司",
        "百貨",
        "shopping mall",
        "購物中心",
        "mall",
    ),
    "food_craft_shop": (
        "手工藝品店",
        "工藝品店",
        "紀念品店",
        "souvenir",
        "craft shop",
    ),

    # 戶外活動
    "outdoor_water_sport": (
        "水上運動",
        "水上活動",
        "水域活動",
        "獨木舟",
        "划船",
        "SUP",
        "浮潛",
        "潛水",
        "水上摩托車",
        "水上腳踏車",
    ),
    "outdoor_ball_sport": (
        "球類運動",
        "球場",
        "棒球場",
        "籃球場",
        "足球場",
        "網球場",
        "高爾夫",
        "golf",
        "羽球館",
    ),
    "outdoor_farm": (
        "農場",
        "牧場",
        "farm",
        "休閒農場",
        "農業體驗",
        "果園採摘",
    ),
    "outdoor_camping": (
        "露營",
        "營地",
        "露營區",
        "camping",
        "glamping",
        "紮營",
    ),
    "outdoor_cycling": (
        "自行車",
        "單車",
        "自行車道",
        "bike",
        "腳踏車",
        "騎行",
    ),
}


DEFAULT_DISPLAY_NAMES: Dict[str, str] = {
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
# 關鍵字模型
# ---------------------------------------------------------------------------


@dataclass
class KeywordVectorResult:
    vector: Dict[str, float]
    raw_scores: Dict[str, float]
    matched_keywords: Dict[str, List[str]] = field(default_factory=dict)


class KeywordVectorModel:
    """依照關鍵字規則計算各分類的分數並正規化。"""

    def __init__(
        self,
        keyword_rules: Mapping[str, KeywordRule] | None = None,
        saturation: float = 3.0,
    ) -> None:
        rules = keyword_rules or DEFAULT_KEYWORD_RULES
        if not rules:
            raise ValueError("keyword_rules must not be empty")

        self._saturation = max(1.0, saturation)
        self._compiled_rules: Dict[str, List[Tuple[str, float, re.Pattern[str]]]] = {}

        for feature, rule_items in rules.items():
            compiled: List[Tuple[str, float, re.Pattern[str]]] = []
            for item in rule_items:
                if isinstance(item, str):
                    keyword, weight = item, 1.0
                else:
                    keyword, weight = item
                keyword = keyword.strip()
                if not keyword or weight <= 0:
                    continue
                pattern = self._compile_pattern(keyword)
                compiled.append((keyword, float(weight), pattern))
            if compiled:
                self._compiled_rules[feature] = compiled

    @staticmethod
    def _compile_pattern(keyword: str) -> re.Pattern[str]:
        escaped = re.escape(keyword)
        if keyword.isascii():
            return re.compile(rf"\b{escaped}\b", flags=re.IGNORECASE)
        return re.compile(escaped, flags=re.IGNORECASE)

    @staticmethod
    def _normalize_texts(texts: Iterable[str | None]) -> str:
        parts: List[str] = []
        for text in texts:
            if not text:
                continue
            parts.append(str(text))
        return " ".join(parts)

    def classify(self, texts: Iterable[str | None]) -> KeywordVectorResult:
        haystack = self._normalize_texts(texts)
        if not haystack.strip():
            empty = {feature: 0.0 for feature in self._compiled_rules}
            return KeywordVectorResult(
                vector=empty.copy(),
                raw_scores=empty.copy(),
                matched_keywords={feature: [] for feature in empty},
            )

        raw_scores: Dict[str, float] = {}
        matched: Dict[str, List[str]] = {}

        for feature, compiled in self._compiled_rules.items():
            score = 0.0
            hits: List[str] = []
            for keyword, weight, pattern in compiled:
                matches = pattern.findall(haystack)
                if matches:
                    score += weight * len(matches)
                    hits.append(keyword)
            raw_scores[feature] = score
            matched[feature] = sorted(set(hits))

        max_score = max(raw_scores.values()) if raw_scores else 0.0
        divisor = max(max_score, self._saturation, 1.0)
        vector = {
            feature: round(min(score / divisor, 1.0), 3)
            for feature, score in raw_scores.items()
        }

        return KeywordVectorResult(vector=vector, raw_scores=raw_scores, matched_keywords=matched)


# 單例供其他模組使用
default_keyword_model = KeywordVectorModel()

