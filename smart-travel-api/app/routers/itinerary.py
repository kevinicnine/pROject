from fastapi import APIRouter
from .. import schemas

router = APIRouter(prefix="/itinerary", tags=["itinerary"])

@router.get("/day/{n}", response_model=schemas.ItineraryOut)
def get_day(n: int):
    samples = {
        1: [
            {"slot":"morning","start":"09:00","name":"宮原眼科","stay_min":60},
            {"slot":"noon","start":"12:00","name":"第二市場午餐","stay_min":90},
            {"slot":"afternoon","start":"14:00","name":"國立自然科學博物館","stay_min":120},
            {"slot":"evening","start":"18:00","name":"逢甲夜市","stay_min":120},
        ],
        2: [
            {"slot":"morning","start":"10:00","name":"審計新村","stay_min":90},
            {"slot":"noon","start":"12:30","name":"勤美誠品綠園道","stay_min":120},
            {"slot":"evening","start":"18:30","name":"一中街夜市","stay_min":120},
        ]
    }
    return schemas.ItineraryOut(day=n, items=[schemas.ItineraryItem(**x) for x in samples.get(n, [])])
