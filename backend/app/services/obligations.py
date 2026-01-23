import json
from pathlib import Path

from sqlalchemy.orm import Session

from app.models import AiActObligation
from app.services.embeddings import embed_texts

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "eu_ai_act_obligations.json"


def seed_obligations(db: Session) -> int:
    obligations = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    existing = {row.reference for row in db.query(AiActObligation).all()}
    to_create = [item for item in obligations if item["reference"] not in existing]
    if not to_create:
        return 0

    embeddings = embed_texts([f"{item['title']}\n{item['summary']}" for item in to_create])
    for item, embedding in zip(to_create, embeddings, strict=True):
        db.add(AiActObligation(**item, embedding=embedding))
    db.commit()
    return len(to_create)

