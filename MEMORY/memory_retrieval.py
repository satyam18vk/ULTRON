"""Ranks memories by relevance, importance, and recency."""
from datetime import datetime, timezone


class MemoryRetrieval:
    def __init__(self, long_term_memory):
        self.storage = long_term_memory

    @staticmethod
    def _recency_score(record):
        value = record.get("updated_at") or record.get("created_at")
        try:
            timestamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
            age_days = max(
                0,
                (datetime.now(timezone.utc) - timestamp).total_seconds()
                / 86400,
            )
            return 1.0 / (1.0 + age_days / 30.0)
        except (TypeError, ValueError, AttributeError):
            return 0.0

    def retrieve(self, query, limit=10, include_archived=False):
        query_terms = set(str(query).lower().split())
        results = []

        for record in self.storage.list_all(
            include_archived=include_archived
        ):
            if record.get("deleted", False):
                continue
            content_terms = set(str(record.get("content", "")).lower().split())
            relevance = (
                len(query_terms & content_terms) / max(1, len(query_terms))
                if query_terms else 0.0
            )
            try:
                importance = max(1, min(5, int(record.get("importance", 3))))
            except (TypeError, ValueError):
                importance = 3

            score = (
                relevance * 0.65
                + (importance / 5) * 0.25
                + self._recency_score(record) * 0.10
            )
            results.append((score, record))

        results.sort(key=lambda item: item[0], reverse=True)
        return [
            {"score": round(score, 4), "memory": record}
            for score, record in results[:max(1, int(limit))]
            if score > 0
        ]
