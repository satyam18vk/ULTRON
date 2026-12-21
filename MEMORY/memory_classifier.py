"""Classifies memory by type, importance, and sensitivity."""


class MemoryClassifier:
    VALID_TYPES = {
        "preference", "fact", "project", "instruction",
        "conversation", "temporary",
    }

    def classify(self, content, metadata=None):
        metadata = metadata or {}
        text = str(content).strip()
        lowered = text.lower()
        if not text:
            raise ValueError("Memory content cannot be empty.")

        if metadata.get("guest_data"):
            return {
                "memory_type": "temporary",
                "importance": 1,
                "sensitivity": "private",
                "owner_only": False,
                "access_mode": "guest",
            }

        memory_type = metadata.get("memory_type")
        if memory_type not in self.VALID_TYPES:
            if any(word in lowered for word in ("i prefer", "i like", "my preference")):
                memory_type = "preference"
            elif any(word in lowered for word in ("project", "building", "developing")):
                memory_type = "project"
            elif any(word in lowered for word in ("always", "never", "remember that")):
                memory_type = "instruction"
            else:
                memory_type = "fact"

        try:
            importance = max(1, min(5, int(metadata.get("importance", 3))))
        except (TypeError, ValueError):
            importance = 3

        access_mode = metadata.get("access_mode")
        if access_mode not in {"guest", "owner", "secret"}:
            access_mode = (
                "secret" if metadata.get("sensitivity") == "secret"
                else "owner" if metadata.get("owner_only", True)
                else "guest"
            )

        return {
            "memory_type": memory_type,
            "importance": importance,
            "sensitivity": metadata.get("sensitivity", "normal"),
            "owner_only": bool(metadata.get("owner_only", True)),
            "access_mode": access_mode,
        }
