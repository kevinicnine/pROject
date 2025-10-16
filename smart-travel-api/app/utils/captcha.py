# app/utils/captcha.py
import base64, io, secrets, time
from typing import Tuple

from captcha.image import ImageCaptcha
from ..settings import settings

# ===== Redis 或記憶體 =====
_REDIS = None
try:
    if settings.redis_url:
        from redis import Redis
        _REDIS = Redis.from_url(settings.redis_url, decode_responses=True)
        _REDIS.ping()  # 試連線
except Exception:
    _REDIS = None  # 連不到就用記憶體

# 記憶體後援（開發機 or Redis 不可用才會用）
_MEMORY_STORE: dict[str, tuple[str, int]] = {}
_LAST_CAPTCHA_ID: str | None = None

_TTL = 180  # 秒：驗證碼 3 分鐘有效
_KEY_PREFIX = "cap:"  # Redis key prefix

def _now() -> int:
    return int(time.time())

def _save(captcha_id: str, answer: str) -> None:
    if _REDIS:
        _REDIS.setex(_KEY_PREFIX + captcha_id, _TTL, answer.lower())
    else:
        _MEMORY_STORE[captcha_id] = (answer.lower(), _now() + _TTL)

def _pop(captcha_id: str) -> str | None:
    if _REDIS:
        pipe = _REDIS.pipeline()
        key = _KEY_PREFIX + captcha_id
        pipe.get(key)
        pipe.delete(key)
        val, _ = pipe.execute()
        return val
    else:
        rec = _MEMORY_STORE.pop(captcha_id, None)
        if not rec:
            return None
        answer, exp = rec
        if _now() > exp:
            return None
        return answer

def generate_captcha() -> Tuple[str, str]:
    """產生驗證碼，回傳 (captcha_id, image_data_url)"""
    # 避免易混淆字元（0O1l）
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    text = ''.join(secrets.choice(alphabet) for _ in range(secrets.choice([4, 5])))

    image = ImageCaptcha(width=160, height=60)
    buf = io.BytesIO()
    image.write(text, buf)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    data_url = f"data:image/png;base64,{b64}"

    captcha_id = secrets.token_urlsafe(16)
    _save(captcha_id, text)
    global _LAST_CAPTCHA_ID
    _LAST_CAPTCHA_ID = captcha_id
    return captcha_id, data_url

def verify_captcha(captcha_id: str, user_input: str) -> bool:
    """驗證使用者輸入是否正確（驗證後即失效）"""
    if not captcha_id or not user_input:
        return False
    answer = _pop(captcha_id)
    if not answer:
        return False
    return user_input.strip().lower() == answer

def verify_latest_captcha(user_input: str) -> bool:
    """驗證最近一次產生的驗證碼（不需提供 captcha_id）。"""
    global _LAST_CAPTCHA_ID
    if not user_input or not _LAST_CAPTCHA_ID:
        return False
    captcha_id = _LAST_CAPTCHA_ID
    ok = verify_captcha(captcha_id, user_input)
    _LAST_CAPTCHA_ID = None
    return ok
