from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AiActObligation, AnalysisRun, DocumentChunk, Finding, PolicyDocument
from app.services.chunking import chunk_pages
from app.services.embeddings import embed_texts
from app.services.gemini import analyze_obligation_with_gemini
from app.services.obligations import seed_obligations
from app.services.pdf import extract_pdf_text


def prepare_policy(db: Session, policy: PolicyDocument) -> None:
    extraction = extract_pdf_text(Path(policy.storage_path))
    policy.page_count = extraction.page_count
    if extraction.requires_ocr:
        policy.status = "ocr_required"
        db.commit()
        return

    chunks = chunk_pages(extraction.pages)
    embeddings = embed_texts([chunk.content for chunk in chunks])
    for chunk, embedding in zip(chunks, embeddings, strict=True):
        db.add(
            DocumentChunk(
                policy_id=policy.id,
                page_number=chunk.page_number,
                section_hint=chunk.section_hint,
                content=chunk.content,
                embedding=embedding,
            )
        )
    policy.status = "ready"
    db.commit()


def run_analysis(db: Session, analysis: AnalysisRun) -> AnalysisRun:
    policy = db.get(PolicyDocument, analysis.policy_id)
    if policy is None:
        raise ValueError("Policy document not found.")

    try:
        analysis.status = "running"
        db.commit()
        if policy.status == "uploaded":
            prepare_policy(db, policy)
        if policy.status == "ocr_required":
            raise RuntimeError("The uploaded PDF appears to require OCR before analysis.")

        seed_obligations(db)
        obligations = db.scalars(select(AiActObligation).order_by(AiActObligation.id)).all()
        chunks = db.scalars(select(DocumentChunk).where(DocumentChunk.policy_id == policy.id)).all()
        for obligation in obligations:
            evidence_chunks = _select_evidence(chunks, obligation.summary)
            payload = analyze_obligation_with_gemini(obligation, evidence_chunks)
            db.add(Finding(analysis_id=analysis.id, obligation_id=obligation.id, **payload.model_dump()))

        analysis.summary = _build_summary(db, analysis.id)
        analysis.status = "completed"
        analysis.completed_at = datetime.now(UTC)
        db.commit()
    except Exception as exc:
        analysis.status = "failed"
        analysis.error_message = str(exc)
        analysis.completed_at = datetime.now(UTC)
        db.commit()
    return analysis


def _select_evidence(chunks: list[DocumentChunk], obligation_summary: str, limit: int = 4) -> list[DocumentChunk]:
    terms = {term.lower().strip(".,;:()") for term in obligation_summary.split() if len(term) > 5}
    scored = []
    for chunk in chunks:
        content = chunk.content.lower()
        score = sum(1 for term in terms if term in content)
        scored.append((score, chunk))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [chunk for _, chunk in scored[:limit]]


def _build_summary(db: Session, analysis_id: int) -> str:
    findings = db.scalars(select(Finding).where(Finding.analysis_id == analysis_id)).all()
    gaps = sum(1 for finding in findings if finding.finding_type == "gap")
    conflicts = sum(1 for finding in findings if finding.finding_type == "conflict")
    partial = sum(1 for finding in findings if finding.finding_type == "partial_coverage")
    return (
        f"Draft analysis completed with {len(findings)} findings: "
        f"{gaps} gaps, {conflicts} conflicts, and {partial} partial coverage items."
    )
