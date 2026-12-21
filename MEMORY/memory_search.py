"""Keyword and tag search across persistent memories."""


class MemorySearch:
    def __init__(self, long_term_memory):
        self.storage = long_term_memory

    def search(self, query, tags=None, include_archived=False, limit=20):
        if not isinstance(query, str):
            raise TypeError("Query must be text.")
        terms = query.lower().split()
        wanted_tags = {str(tag).lower() for tag in (tags or [])}
        records = self.storage.list_all(include_archived=include_archived)
        results = []

        for record in records:
            content = str(record.get("content", "")).lower()
            record_tags = {
                str(tag).lower() for tag in record.get("tags", [])
            }
            if wanted_tags and not wanted_tags.issubset(record_tags):
                continue
            if terms and not all(term in content for term in terms):
                continue
            results.append(record)

        return results[:max(1, int(limit))]

    def search_by_tag(self, tag, limit=20):
        return self.search("", tags=[tag], limit=limit)
