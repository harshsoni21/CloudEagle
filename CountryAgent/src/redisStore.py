import redis
import json
from CloudEagle.AppLogging import app_logger

class RedisStore:
    """
    Handles Redis connection and basic caching abstraction.
    Gracefully falls back to None if Redis is unavailable.
    """
    def __init__(self, host='localhost', port=6379, db=0):
        # Temporarily mock redis to debug boot hang
        self.client = None
        app_logger.warning("Redis initialization skipped for debugging. Graph running without cache.")

    def get_cache(self, key):
        if self.client:
            try:
                data = self.client.get(key)
                if data:
                    return json.loads(data)
            except Exception as e:
                app_logger.error(f"Redis GET error: {e}")
        return None

    def set_cache(self, key, value, ttl=3600):
        if self.client:
            try:
                self.client.setex(key, ttl, json.dumps(value))
            except Exception as e:
                app_logger.error(f"Redis SET error: {e}")

# Global instantiation for node access
redis_store = RedisStore()
