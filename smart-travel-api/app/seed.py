from sqlalchemy.orm import Session

from . import models
from .db import SessionLocal, init_db
from .keyword_model import default_keyword_model


def run() -> None:
    init_db()
    db: Session = SessionLocal()

    try:
        category_codes = list(default_keyword_model.classify(["sample"]).vector.keys())
        for code in category_codes:
            if not db.query(models.Category).filter_by(name=code).first():
                db.add(models.Category(name=code))
        db.commit()

        categories = {c.name: c for c in db.query(models.Category).all()}

        sample_spots = [
            (
                "宮原眼科",
                "臺中市",
                4.5,
                {
                    "food_cafe": 0.8,
                    "food_craft_shop": 0.6,
                    "culture_heritage": 0.3,
                },
                ["food_cafe", "food_craft_shop"],
            ),
            (
                "國立自然科學博物館",
                "臺中市",
                4.6,
                {
                    "culture_museum": 0.95,
                    "culture_creative_park": 0.4,
                    "leisure_concert_hall": 0.2,
                },
                ["culture_museum", "culture_creative_park"],
            ),
            (
                "高美濕地",
                "臺中市",
                4.4,
                {
                    "natural_lake_river": 0.8,
                    "natural_beach": 0.6,
                    "outdoor_cycling": 0.3,
                    "outdoor_water_sport": 0.2,
                },
                ["natural_lake_river", "natural_beach"],
            ),
            (
                "逢甲夜市",
                "臺中市",
                4.3,
                {
                    "leisure_night_market": 0.95,
                    "food_street_food": 0.9,
                    "food_department_store": 0.3,
                },
                ["leisure_night_market", "food_street_food"],
            ),
        ]

        for name, city, rating, vector, codes in sample_spots:
            if db.query(models.Spot).filter_by(name=name).first():
                continue
            spot = models.Spot(name=name, city=city, rating=rating, vector=vector)
            spot.categories = [categories[code] for code in codes if code in categories]
            db.add(spot)

        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    run()
