from __future__ import annotations

from typing import List

from ..observability import observe

_DOCS = {
    "refund": "Refunds are processed within 5-7 business days to the original payment method.",
    "shipping": "Standard shipping takes 3-5 business days; express is 1-2 days.",
    "returns": "Items can be returned within 30 days of delivery in original condition.",
    "warranty": "All electronics include a 1-year limited warranty.",
    "account": "You can reset your password from the account settings page.",
    "order": "Track an order from your account's Orders page, or ask support with the order ID.",
}


@observe("search_kb")
def search_kb(query: str, top_k: int = 3) -> List[str]:
    terms = [t for t in query.lower().split() if t]
    scored = []
    for key, body in _DOCS.items():
        hits = sum(1 for t in terms if t in key or t in body.lower())
        if hits:
            scored.append((hits, body))
    scored.sort(key=lambda x: x[0], reverse=True)
    ranked = [body for _, body in scored]
    return ranked[:top_k] or [_DOCS["order"]]
