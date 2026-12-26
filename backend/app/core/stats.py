"""
访问统计（内存版）

说明：
- 只记录"谁在什么时候访问了哪个接口"，不落库
- 服务重启后计数清零，适合比赛演示场景
"""

import threading
import time
from collections import deque


class RequestTracker:
    """记录请求流水和用户最后活跃时间"""

    def __init__(self, recent_limit: int = 200):
        self._lock = threading.Lock()
        self._recent = deque(maxlen=recent_limit)
        self._last_seen = {}
        self._total = 0
        self._started_at = time.time()

    def record(self, user_id, method: str, path: str, status_code: int, ip: str):
        now = time.time()
        with self._lock:
            self._total += 1
            self._recent.appendleft({
                "time": now,
                "user_id": user_id,
                "method": method,
                "path": path,
                "status": status_code,
                "ip": ip,
            })
            if user_id:
                self._last_seen[user_id] = {"time": now, "path": path, "ip": ip}

    def active_users(self, within_seconds: int):
        now = time.time()
        with self._lock:
            return [
                {
                    "user_id": uid,
                    "last_seen_seconds": int(now - info["time"]),
                    "path": info["path"],
                    "ip": info["ip"],
                }
                for uid, info in self._last_seen.items()
                if now - info["time"] <= within_seconds
            ]

    def recent_requests(self, limit: int = 20):
        with self._lock:
            return list(self._recent)[:limit]

    def total_requests(self) -> int:
        with self._lock:
            return self._total

    def uptime_seconds(self) -> int:
        return int(time.time() - self._started_at)


tracker = RequestTracker()
