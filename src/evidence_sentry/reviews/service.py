from datetime import datetime, timezone
from typing import Any
from uuid import uuid4


class HumanReviewService:
    def __init__(self) -> None:
        self.pending: list[dict[str, Any]] = []

    def enqueue(self, action_id: str, reason: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
        item = {
            "review_id": f"review-{uuid4().hex[:12]}",
            "action_id": action_id,
            "reason": reason,
            "context": context or {},
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        self.pending.append(item)
        return item
