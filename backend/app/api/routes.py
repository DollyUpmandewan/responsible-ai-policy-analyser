from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database import get_db
from app.models import AnalysisRun, DraftDocument, Finding, PolicyDocument
from app.schemas import AnalysisRead, DraftRead, FindingRead, PolicyDocumentRead, ReportRead
from app.services.analysis import run_analysis
from app.services.draft import build_markdown_draft, draft_to_docx_bytes

router = APIRouter(prefix="/api")


@router.post("/policies", response_model=PolicyDocumentRead)
async def upload_policy(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF uploads are supported.")

    data = await file.read()
    max_bytes = settings.max_upload_mb * 1024 * 1024
    if len(data) > max_bytes:
        raise HTTPException(status_code=413, detail=f"Upload exceeds {settings.max_upload_mb} MB.")

    settings.storage_dir.mkdir(parents=True, exist_ok=True)
    safe_name = Path(file.filename or "policy.pdf").name
    storage_path = settings.storage_dir / f"{uuid4()}-{safe_name}"
    storage_path.write_bytes(data)

    policy = PolicyDocument(filename=safe_name, storage_path=str(storage_path))
    db.add(policy)
    db.commit()
    db.refresh(policy)
    return policy


@router.get("/policies", response_model=list[PolicyDocumentRead])
def list_policies(db: Session = Depends(get_db)):
    return db.scalars(select(PolicyDocument).order_by(PolicyDocument.created_at.desc())).all()


@router.post("/policies/{policy_id}/analyze", response_model=AnalysisRead)
def analyze_policy(policy_id: int, db: Session = Depends(get_db)):
    if db.get(PolicyDocument, policy_id) is None:
        raise HTTPException(status_code=404, detail="Policy not found.")
    analysis = AnalysisRun(policy_id=policy_id)
    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    return run_analysis(db, analysis)


@router.get("/analyses/{analysis_id}", response_model=AnalysisRead)
def get_analysis(analysis_id: int, db: Session = Depends(get_db)):
    analysis = db.get(AnalysisRun, analysis_id)
    if analysis is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return analysis


@router.get("/analyses/{analysis_id}/findings", response_model=list[FindingRead])
def get_findings(analysis_id: int, db: Session = Depends(get_db)):
    findings = db.scalars(select(Finding).where(Finding.analysis_id == analysis_id)).all()
    return [_finding_read(finding) for finding in findings]


@router.get("/analyses/{analysis_id}/report", response_model=ReportRead)
def get_report(analysis_id: int, db: Session = Depends(get_db)):
    analysis = db.get(AnalysisRun, analysis_id)
    if analysis is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    findings = get_findings(analysis_id, db)
    return ReportRead(
        analysis_id=analysis_id,
        summary=analysis.summary or "Analysis has not produced a summary yet.",
        findings=findings,
    )


@router.post("/analyses/{analysis_id}/draft", response_model=DraftRead)
def create_draft(analysis_id: int, db: Session = Depends(get_db)):
    analysis = db.get(AnalysisRun, analysis_id)
    if analysis is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    findings = db.scalars(select(Finding).where(Finding.analysis_id == analysis_id)).all()
    markdown, change_log = build_markdown_draft(analysis, findings)
    draft = DraftDocument(
        analysis_id=analysis_id,
        title="Updated AI Governance Policy Draft",
        markdown_content=markdown,
        change_log=change_log,
    )
    db.add(draft)
    db.commit()
    db.refresh(draft)
    return draft


@router.get("/drafts/{draft_id}/download")
def download_draft(draft_id: int, format: str = "md", db: Session = Depends(get_db)):
    draft = db.get(DraftDocument, draft_id)
    if draft is None:
        raise HTTPException(status_code=404, detail="Draft not found.")
    if format == "md":
        return Response(
            draft.markdown_content,
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="updated-policy-draft.md"'},
        )
    if format == "docx":
        return Response(
            draft_to_docx_bytes(draft),
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={"Content-Disposition": 'attachment; filename="updated-policy-draft.docx"'},
        )
    raise HTTPException(status_code=400, detail="Unsupported format. Use md or docx.")


def _finding_read(finding: Finding) -> FindingRead:
    return FindingRead(
        id=finding.id,
        analysis_id=finding.analysis_id,
        obligation_reference=finding.obligation.reference,
        obligation_title=finding.obligation.title,
        risk_area=finding.obligation.risk_area,
        finding_type=finding.finding_type,
        severity=finding.severity,
        policy_evidence=finding.policy_evidence,
        act_reference=finding.act_reference,
        explanation=finding.explanation,
        recommended_measure=finding.recommended_measure,
        draft_clause=finding.draft_clause,
    )

