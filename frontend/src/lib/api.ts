export type PolicyDocument = {
  id: number
  filename: string
  status: string
  page_count: number
  created_at: string
}

export type Analysis = {
  id: number
  policy_id: number
  status: string
  summary?: string | null
  error_message?: string | null
  created_at: string
  completed_at?: string | null
}

export type Finding = {
  id: number
  analysis_id: number
  obligation_reference: string
  obligation_title: string
  risk_area: string
  finding_type: "gap" | "conflict" | "partial_coverage" | "covered" | "unclear"
  severity: "critical" | "high" | "medium" | "low" | "info"
  policy_evidence: string
  act_reference: string
  explanation: string
  recommended_measure: string
  draft_clause: string
}

export type Report = {
  analysis_id: number
  summary: string
  findings: Finding[]
}

export type DraftDocument = {
  id: number
  analysis_id: number
  title: string
  markdown_content: string
  change_log: Array<Record<string, unknown>>
  created_at: string
}

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000"

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, options)
  if (!response.ok) {
    const message = await response.text()
    throw new Error(message || `Request failed with ${response.status}`)
  }
  return response.json() as Promise<T>
}

export async function uploadPolicy(file: File) {
  const formData = new FormData()
  formData.append("file", file)
  return request<PolicyDocument>("/api/policies", {
    method: "POST",
    body: formData
  })
}

export async function analyzePolicy(policyId: number) {
  return request<Analysis>(`/api/policies/${policyId}/analyze`, { method: "POST" })
}

export async function fetchFindings(analysisId: number) {
  return request<Finding[]>(`/api/analyses/${analysisId}/findings`)
}

export async function fetchReport(analysisId: number) {
  return request<Report>(`/api/analyses/${analysisId}/report`)
}

export async function createDraft(analysisId: number) {
  return request<DraftDocument>(`/api/analyses/${analysisId}/draft`, { method: "POST" })
}

export function draftDownloadUrl(draftId: number, format: "md" | "docx") {
  return `${API_BASE}/api/drafts/${draftId}/download?format=${format}`
}

