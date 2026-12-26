"""Export the selected digest items as a small JSON file for the Techbgn writer bot.

The file is written to data/topics/latest.json (plus a dated copy) right after
selection, so the topics are available even if later steps fail.
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from ..models import ContentItem


def _score(item: ContentItem):
    analysis = item.processing.analysis if item.processing else None
    return analysis.score if analysis and analysis.score is not None else None


def export_topics(items: Iterable[ContentItem], data_dir: Path, total_fetched: int = 0) -> Path:
    rows = []
    for item in items:
        analysis = item.processing.analysis if item.processing else None
        rows.append({
            "title": item.title,
            "url": str(item.url),
            "source": item.source_type.value,
            "score": _score(item),
            "summary": (analysis.summary if analysis else "") or "",
            "reason": (analysis.reason if analysis else "") or "",
            "tags": list(analysis.tags) if analysis else [],
            "published_at": item.published_at.isoformat() if item.published_at else None,
        })
    rows.sort(key=lambda r: (r["score"] is None, -(r["score"] or 0)))

    now = datetime.now(timezone.utc)
    payload = {
        "generated_at": now.isoformat(),
        "total_fetched": total_fetched,
        "count": len(rows),
        "items": rows,
    }
    out_dir = Path(data_dir) / "topics"
    out_dir.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, indent=2)
    (out_dir / f"{now.date().isoformat()}.json").write_text(text, encoding="utf-8")
    latest = out_dir / "latest.json"
    latest.write_text(text, encoding="utf-8")
    return latest
