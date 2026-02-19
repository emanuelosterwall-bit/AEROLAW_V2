import { FileText, Search, MessageSquare, AlertTriangle } from "lucide-react";
import { useDocuments } from "../hooks/useDocuments";
import { useAnalyses } from "../hooks/useAnalysis";
import { useConversations } from "../hooks/useChat";
import Header from "../components/layout/Header";
import Card, { CardBody } from "../components/ui/Card";

function StatCard({
  icon: Icon,
  label,
  value,
  color,
}: {
  icon: typeof FileText;
  label: string;
  value: number;
  color: string;
}) {
  return (
    <Card>
      <CardBody className="flex items-center gap-4">
        <div className={`p-3 rounded-lg ${color}`}>
          <Icon className="h-6 w-6" />
        </div>
        <div>
          <p className="text-2xl font-bold text-navy-900">{value}</p>
          <p className="text-sm text-navy-500">{label}</p>
        </div>
      </CardBody>
    </Card>
  );
}

export default function Dashboard() {
  const { data: docs } = useDocuments();
  const { data: analyses } = useAnalyses();
  const { data: conversations } = useConversations();

  const readyDocs = docs?.documents.filter((d) => d.status === "ready").length ?? 0;
  const totalAnalyses = analyses?.total ?? 0;
  const totalConvos = conversations?.total ?? 0;
  const highRiskGaps =
    analyses?.analyses.reduce(
      (acc, a) => acc + a.gaps.filter((g) => g.risk_level === "high").length,
      0
    ) ?? 0;

  return (
    <div>
      <Header
        title="Dashboard"
        description="Overview of your aviation compliance workspace"
      />

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <StatCard
          icon={FileText}
          label="Documents Ready"
          value={readyDocs}
          color="bg-navy-50 text-navy-600"
        />
        <StatCard
          icon={Search}
          label="Analyses Run"
          value={totalAnalyses}
          color="bg-blue-50 text-blue-600"
        />
        <StatCard
          icon={MessageSquare}
          label="Conversations"
          value={totalConvos}
          color="bg-emerald-50 text-emerald-600"
        />
        <StatCard
          icon={AlertTriangle}
          label="High Risk Gaps"
          value={highRiskGaps}
          color="bg-red-50 text-red-600"
        />
      </div>

      <Card>
        <CardBody>
          <h2 className="text-lg font-semibold text-navy-800 mb-4">
            Getting Started
          </h2>
          <div className="space-y-3">
            <div className="flex items-start gap-3 p-3 rounded-lg bg-navy-50">
              <span className="flex-shrink-0 h-6 w-6 rounded-full bg-navy-700 text-white text-xs flex items-center justify-center font-bold">
                1
              </span>
              <div>
                <p className="text-sm font-medium text-navy-800">
                  Upload your Operations Manual
                </p>
                <p className="text-xs text-navy-500">
                  Go to Documents and upload your OM-A, OM-B, or other
                  operations manuals (PDF or DOCX).
                </p>
              </div>
            </div>
            <div className="flex items-start gap-3 p-3 rounded-lg bg-navy-50">
              <span className="flex-shrink-0 h-6 w-6 rounded-full bg-navy-700 text-white text-xs flex items-center justify-center font-bold">
                2
              </span>
              <div>
                <p className="text-sm font-medium text-navy-800">
                  Run Compliance Analysis
                </p>
                <p className="text-xs text-navy-500">
                  Once your document is processed, click "Analyze" to compare it
                  against EASA regulations.
                </p>
              </div>
            </div>
            <div className="flex items-start gap-3 p-3 rounded-lg bg-navy-50">
              <span className="flex-shrink-0 h-6 w-6 rounded-full bg-navy-700 text-white text-xs flex items-center justify-center font-bold">
                3
              </span>
              <div>
                <p className="text-sm font-medium text-navy-800">
                  Ask Questions
                </p>
                <p className="text-xs text-navy-500">
                  Use the Q&A Chat to ask compliance questions in plain language
                  and get answers with regulation citations.
                </p>
              </div>
            </div>
          </div>
        </CardBody>
      </Card>
    </div>
  );
}
