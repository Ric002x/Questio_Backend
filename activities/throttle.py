import time

from django.core.cache import cache
from rest_framework.throttling import BaseThrottle


class ActivityCreateThrottle(BaseThrottle):
    duration = 3600  # 1 hora

    def get_cache_key(self, request):
        if request.user.is_authenticated:
            ident = f"user_{request.user.pk}"
        else:
            ident = f"ip_{self.get_ident(request)}"

        return f"activity_throttle_{ident}"

    def allow_request(self, request, view):
        self.key = self.get_cache_key(request)
        self.limit = 4 if request.user.is_authenticated else 2

        now = time.time()

        self.history = cache.get(self.key, [])
        self.history = [
            timestamp for timestamp in self.history
            if timestamp > now - self.duration
        ]

        return len(self.history) < self.limit

    def wait(self):
        if len(self.history) >= self.limit:
            return max(0, self.history[0] + self.duration - time.time())

        return None

    def record_success(self, request):
        self.history.append(time.time())
        cache.set(self.key, self.history, timeout=self.duration)
