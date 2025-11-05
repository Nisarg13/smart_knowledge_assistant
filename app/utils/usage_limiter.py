import datetime
import redis
from app.config import settings

class UsageLimiter:
    def __init__(self):
        self.r = redis.from_url(settings.REDIS_URL, decode_responses=True)

    def _key(self, user_id: str) -> str:
        day = datetime.datetime.utcnow().strftime("%Y-%m-%d")
        return f"qcount:{user_id}:{day}"

    def increment_and_check(self, user_id: str, daily_limit: int) -> tuple[bool, int]:
        key = self._key(user_id)
        pipe = self.r.pipeline()
        pipe.incr(key)
        pipe.expire(key, 60 * 60 * 24 * 2)
        count, _ = pipe.execute()
        return (int(count) <= daily_limit, int(count))

limiter = UsageLimiter()
