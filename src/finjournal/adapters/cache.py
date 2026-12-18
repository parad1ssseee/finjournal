import json

from redis import Redis, RedisError
from redis.backoff import NoBackoff
from redis.retry import Retry


class Cache:
    def __init__(self, cfg):
        self.ttl = cfg.ttl
        self.client = (
            Redis.from_url(
                cfg.cache_url.get_secret_value(),
                socket_timeout=0.25,
                socket_connect_timeout=0.25,
                retry=Retry(NoBackoff(), 0),
            )
            if cfg.app_env != "local"
            else None
        )

    def ping(self):
        return bool(self.client and self.client.ping())

    def read(self, key):
        if not self.client:
            return None
        try:
            value = self.client.get(key)
            return json.loads(value) if isinstance(value, bytes) else None
        except (RedisError, ValueError):
            return None

    def write(self, key, data):
        if self.client:
            try:
                self.client.setex(key, self.ttl, json.dumps(data))
            except RedisError:
                pass
