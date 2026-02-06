from io import BytesIO

from docx import Document

from app.models import AnalysisRun, DraftDocument, Finding


def build_markdown_draft(analysis: AnalysisRun, findings: list[Finding]) -> tuple[str, list[dict]]:
    title = "Updated AI Governance Policy Draft"
    lines = [
        f"# {title}",
        "",
        "> Draft generated for policy review. This document is not legal advice.",
        "",
        "## Purpose",
        "This policy establishes controls for responsible AI governance aligned to core EU AI Act obligations.",
        "",
        "## Governance Commitments",
    ]
    change_log: list[dict] = []
    actionable = [finding for finding in findings if finding.finding_type != "covered"]
    for index, finding in enumerate(actionable, start=1):
        heading = f"{index}. {finding.obligation.reference}: {finding.obligation.title}"
        lines.extend(["", f"### {heading}", finding.draft_clause.strip()])
        change_log.append(
            {
                "finding_id": finding.id,
                "reference": finding.obligation.reference,
                "change": finding.recommended_measure,
            }
        )

    if not actionable:
        lines.extend(["", "No substantive policy revisions were generated from the current findings."])

    lines.extend(
        [
            "",
            "## Change Log",
            *[
                f"- {item['reference']}: {item['change']}"
                for item in change_log
            ],
        ]
    )
    return "\n".join(lines), change_log


def draft_to_docx_bytes(draft: DraftDocument) -> bytes:
    document = Document()
    for line in draft.markdown_content.splitlines():
        if line.startswith("# "):
            document.add_heading(line[2:], level=1)
        elif line.startswith("## "):
            document.add_heading(line[3:], level=2)
        elif line.startswith("### "):
            document.add_heading(line[4:], level=3)
        elif line.startswith("- "):
            document.add_paragraph(line[2:], style="List Bullet")
        elif line.startswith("> "):
            document.add_paragraph(line[2:])
        elif line.strip():
            document.add_paragraph(line)

    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()

