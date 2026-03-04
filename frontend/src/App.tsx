import { useMemo, useState } from "react"
import { DownloadIcon, FileSearchIcon, FileTextIcon, Loader2Icon, UploadIcon } from "lucide-react"

import {
  analyzePolicy,
  createDraft,
  draftDownloadUrl,
  fetchFindings,
  fetchReport,
  type Analysis,
  type DraftDocument,
  type Finding,
  type PolicyDocument,
  type Report,
  uploadPolicy
} from "@/lib/api"
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle
} from "@/components/ui/card"
import { Field, FieldDescription, FieldGroup, FieldLabel } from "@/components/ui/field"
import { Input } from "@/components/ui/input"
import { Progress } from "@/components/ui/progress"
import { Separator } from "@/components/ui/separator"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"

type Stage = "idle" | "uploading" | "analyzing" | "ready" | "drafting" | "error"

const progressByStage: Record<Stage, number> = {
  idle: 0,
  uploading: 25,
  analyzing: 65,
  ready: 100,
  drafting: 85,
  error: 100
}

function App() {
  const [file, setFile] = useState<File | null>(null)
  const [stage, setStage] = useState<Stage>("idle")
  const [policy, setPolicy] = useState<PolicyDocument | null>(null)
  const [analysis, setAnalysis] = useState<Analysis | null>(null)
  const [findings, setFindings] = useState<Finding[]>([])
  const [report, setReport] = useState<Report | null>(null)
  const [draft, setDraft] = useState<DraftDocument | null>(null)
  const [activeTab, setActiveTab] = useState("findings")
  const [error, setError] = useState<string | null>(null)

  const findingCounts = useMemo(() => {
    return findings.reduce<Record<string, number>>((counts, finding) => {
      counts[finding.finding_type] = (counts[finding.finding_type] ?? 0) + 1
      return counts
    }, {})
  }, [findings])

  async function handleAnalyze() {
    if (!file) {
      setError("Choose a policy PDF before starting analysis.")
      setStage("error")
      return
    }

    try {
      setError(null)
      setDraft(null)
      setFindings([])
      setReport(null)
      setStage("uploading")
      const uploaded = await uploadPolicy(file)
      setPolicy(uploaded)
      setStage("analyzing")
      const completed = await analyzePolicy(uploaded.id)
      setAnalysis(completed)
      if (completed.status === "failed") {
        throw new Error(completed.error_message ?? "Analysis failed.")
      }
      const [nextFindings, nextReport] = await Promise.all([
        fetchFindings(completed.id),
        fetchReport(completed.id)
      ])
      setFindings(nextFindings)
      setReport(nextReport)
      setStage("ready")
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unexpected analysis error.")
      setStage("error")
    }
  }

  async function handleCreateDraft() {
    if (!analysis) {
      return
    }
    try {
      setError(null)
      setStage("drafting")
      const nextDraft = await createDraft(analysis.id)
      setDraft(nextDraft)
      setActiveTab("draft")
      setStage("ready")
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Draft generation failed.")
      setStage("error")
    }
  }

  const busy = stage === "uploading" || stage === "analyzing" || stage === "drafting"

  return (
    <main className="min-h-screen">
      <div className="mx-auto flex w-full max-w-7xl flex-col gap-6 px-4 py-6 md:px-8">
        <section className="flex flex-col gap-3">
          <div className="flex flex-col gap-2 md:flex-row md:items-end md:justify-between">
            <div className="flex flex-col gap-2">
              <h1 className="text-3xl font-semibold tracking-normal">EU AI Act Policy Analyzer</h1>
              <p className="max-w-3xl text-sm text-muted-foreground">
                Upload a policy PDF, compare it to core EU AI Act obligations, review evidence-first
                findings, and generate an editable updated draft.
              </p>
            </div>
            <Badge variant="secondary">Gemini 3.1 Flash-Lite</Badge>
          </div>
          <Progress value={progressByStage[stage]} />
        </section>

        {error ? (
          <Alert>
            <AlertTitle>Workflow needs attention</AlertTitle>
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        ) : null}

        <div className="grid gap-6 lg:grid-cols-[380px_1fr]">
          <Card>
            <CardHeader>
              <CardTitle>Policy Upload</CardTitle>
              <CardDescription>Use a text-based English PDF for this version.</CardDescription>
            </CardHeader>
            <CardContent>
              <FieldGroup>
                <Field data-invalid={stage === "error" && !file ? true : undefined}>
                  <FieldLabel htmlFor="policy-file">Policy PDF</FieldLabel>
                  <Input
                    id="policy-file"
                    accept="application/pdf"
                    aria-invalid={stage === "error" && !file}
                    disabled={busy}
                    type="file"
                    onChange={(event) => setFile(event.target.files?.[0] ?? null)}
                  />
                  <FieldDescription>
                    Uploaded files are stored by the backend and indexed in Postgres with pgvector.
                  </FieldDescription>
                </Field>
              </FieldGroup>
            </CardContent>
            <CardFooter>
              <Button disabled={busy} onClick={handleAnalyze}>
                {busy ? <Loader2Icon data-icon="inline-start" /> : <UploadIcon data-icon="inline-start" />}
                {stage === "analyzing" ? "Analyzing" : "Upload and Analyze"}
              </Button>
            </CardFooter>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Run Status</CardTitle>
              <CardDescription>
                {policy ? policy.filename : "No policy has been uploaded in this session."}
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid gap-4 md:grid-cols-4">
                <Metric label="Policy" value={policy?.status ?? "Waiting"} />
                <Metric label="Analysis" value={analysis?.status ?? "Not started"} />
                <Metric label="Gaps" value={String(findingCounts.gap ?? 0)} />
                <Metric label="Conflicts" value={String(findingCounts.conflict ?? 0)} />
              </div>
              <Separator className="my-5" />
              <div className="flex flex-wrap gap-2">
                <Badge variant="outline">{findings.length} findings</Badge>
                <Badge variant="outline">{findingCounts.partial_coverage ?? 0} partial coverage</Badge>
                <Badge variant="outline">{findingCounts.unclear ?? 0} unclear</Badge>
                <Badge variant="outline">{findingCounts.covered ?? 0} covered</Badge>
              </div>
            </CardContent>
            <CardFooter>
              <Button disabled={!analysis || busy || findings.length === 0} variant="outline" onClick={handleCreateDraft}>
                {stage === "drafting" ? <Loader2Icon data-icon="inline-start" /> : <FileTextIcon data-icon="inline-start" />}
                Generate Draft
              </Button>
              {draft ? (
                <>
                  <Button variant="secondary" onClick={() => window.open(draftDownloadUrl(draft.id, "md"), "_blank")}>
                    <DownloadIcon data-icon="inline-start" />
                    Markdown
                  </Button>
                  <Button variant="secondary" onClick={() => window.open(draftDownloadUrl(draft.id, "docx"), "_blank")}>
                    <DownloadIcon data-icon="inline-start" />
                    DOCX
                  </Button>
                </>
              ) : null}
            </CardFooter>
          </Card>
        </div>

        <Tabs value={activeTab} onValueChange={setActiveTab}>
          <TabsList>
            <TabsTrigger value="findings">Findings</TabsTrigger>
            <TabsTrigger value="report">Report</TabsTrigger>
            <TabsTrigger value="draft">Draft</TabsTrigger>
          </TabsList>
          <TabsContent value="findings">
            <Card>
              <CardHeader>
                <CardTitle>Structured Findings</CardTitle>
                <CardDescription>Evidence, obligation mapping, severity, and recommended measures.</CardDescription>
              </CardHeader>
              <CardContent>
                {findings.length > 0 ? <FindingsTable findings={findings} /> : <EmptyFindings />}
              </CardContent>
            </Card>
          </TabsContent>
          <TabsContent value="report">
            <Card>
              <CardHeader>
                <CardTitle>Narrative Report</CardTitle>
                <CardDescription>Generated from the same persisted structured findings.</CardDescription>
              </CardHeader>
              <CardContent>
                <p className="whitespace-pre-wrap text-sm leading-6 text-muted-foreground">
                  {report?.summary ?? "Run an analysis to generate the report summary."}
                </p>
              </CardContent>
            </Card>
          </TabsContent>
          <TabsContent value="draft">
            <Card>
              <CardHeader>
                <CardTitle>Updated Draft</CardTitle>
                <CardDescription>Clean revised policy draft with a change log.</CardDescription>
              </CardHeader>
              <CardContent>
                <pre className="max-h-[560px] overflow-auto rounded-md bg-muted p-4 text-sm leading-6">
                  {draft?.markdown_content ?? "Generate a draft after reviewing findings."}
                </pre>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </main>
  )
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex flex-col gap-1 rounded-md border bg-background p-3">
      <span className="text-xs font-medium text-muted-foreground">{label}</span>
      <span className="truncate text-lg font-semibold">{value}</span>
    </div>
  )
}

function FindingsTable({ findings }: { findings: Finding[] }) {
  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Obligation</TableHead>
          <TableHead>Type</TableHead>
          <TableHead>Severity</TableHead>
          <TableHead>Recommendation</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {findings.map((finding) => (
          <TableRow key={finding.id}>
            <TableCell>
              <div className="flex flex-col gap-1">
                <span className="font-medium">{finding.obligation_reference}</span>
                <span className="text-muted-foreground">{finding.obligation_title}</span>
              </div>
            </TableCell>
            <TableCell>
              <Badge variant={finding.finding_type === "conflict" ? "destructive" : "secondary"}>
                {finding.finding_type.replace("_", " ")}
              </Badge>
            </TableCell>
            <TableCell>
              <Badge variant={finding.severity === "critical" || finding.severity === "high" ? "destructive" : "outline"}>
                {finding.severity}
              </Badge>
            </TableCell>
            <TableCell className="min-w-[360px]">
              <div className="flex flex-col gap-2">
                <span>{finding.recommended_measure}</span>
                <span className="text-muted-foreground">{finding.policy_evidence}</span>
              </div>
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  )
}

function EmptyFindings() {
  return (
    <Alert>
      <FileSearchIcon />
      <AlertTitle>No findings yet</AlertTitle>
      <AlertDescription>
        Upload a policy PDF and run analysis to populate the checklist.
      </AlertDescription>
    </Alert>
  )
}

export default App
