import { useParams, Link, useNavigate } from "react-router-dom";
import {
  useAnalysis,
  useAnalyses,
  useDeleteAnalysis,
  useDeleteAllAnalyses,
} from "../hooks/useAnalysis";
import Header from "../components/layout/Header";
import ComplianceScore from "../components/analysis/ComplianceScore";
import GapAnalysisReport from "../components/analysis/GapAnalysisReport";
import Card, { CardBody } from "../components/ui/Card";
import Badge from "../components/ui/Badge";
import Button from "../components/ui/Button";
import Spinner from "../components/ui/Spinner";
import EmptyState from "../components/ui/EmptyState";
import { Search, Trash2 } from "lucide-react";

function AnalysisList() {
  const { data, isLoading } = useAnalyses();
  const deleteOne = useDeleteAnalysis();
  const deleteAll = useDeleteAllAnalyses();

  if (isLoading) {
    return (
      <div className="flex justify-center py-12">
        <Spinner size="lg" />
      </div>
    );
  }

  if (!data?.analyses.length) {
    return (
      <EmptyState
        icon={<Search className="h-12 w-12" />}
        title="No analyses yet"
        description="Upload a document and click 'Analyze' to run your first compliance analysis."
      />
    );
  }

  return (
    <div>
      <div className="flex justify-end mb-4">
        <Button
          variant="danger"
          size="sm"
          onClick={() => {
            if (confirm("Delete all analyses? This cannot be undone.")) {
              deleteAll.mutate();
            }
          }}
        >
          <Trash2 className="h-4 w-4 mr-1" />
          Clear All
        </Button>
      </div>
      <div className="space-y-3">
        {data.analyses.map((analysis) => (
          <Card
            key={analysis.id}
            className="hover:border-navy-300 transition-colors"
          >
            <CardBody className="flex items-center justify-between">
              <Link to={`/analysis/${analysis.id}`} className="flex-1">
                <div>
                  <p className="font-medium text-navy-800">
                    {analysis.chapter_key
                      ? analysis.chapter_key
                      : `Full Analysis ${analysis.id.slice(0, 8)}`}
                  </p>
                  <p className="text-xs text-navy-500 mt-1">
                    {new Date(analysis.created_at).toLocaleDateString()}
                  </p>
                </div>
              </Link>
              <div className="flex items-center gap-3">
                {analysis.overall_score !== null && (
                  <span className="text-lg font-bold text-navy-700">
                    {Number(analysis.overall_score).toFixed(0)}%
                  </span>
                )}
                <Badge
                  variant={
                    analysis.status === "completed"
                      ? "success"
                      : analysis.status === "running"
                      ? "warning"
                      : "danger"
                  }
                >
                  {analysis.status}
                </Badge>
                <button
                  onClick={(e) => {
                    e.preventDefault();
                    deleteOne.mutate(analysis.id);
                  }}
                  className="p-1.5 rounded-lg text-navy-400 hover:text-red-600 hover:bg-red-50 transition-colors"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            </CardBody>
          </Card>
        ))}
      </div>
    </div>
  );
}

function AnalysisDetail({ id }: { id: string }) {
  const { data: analysis, isLoading } = useAnalysis(id);
  const deleteOne = useDeleteAnalysis();
  const navigate = useNavigate();

  if (isLoading || !analysis) {
    return (
      <div className="flex flex-col items-center justify-center py-16">
        <Spinner size="lg" />
        <p className="mt-4 text-sm text-navy-500">Loading analysis...</p>
      </div>
    );
  }

  if (analysis.status === "running") {
    return (
      <div className="flex flex-col items-center justify-center py-16">
        <Spinner size="lg" />
        <p className="mt-4 text-sm text-navy-600 font-medium">
          Running compliance analysis...
        </p>
        <p className="mt-1 text-xs text-navy-500">
          This may take a few minutes depending on document size.
        </p>
        <Button
          variant="danger"
          size="sm"
          className="mt-4"
          onClick={() => {
            deleteOne.mutate(id, {
              onSuccess: () => navigate("/analysis"),
            });
          }}
        >
          <Trash2 className="h-4 w-4 mr-1" />
          Cancel & Delete
        </Button>
      </div>
    );
  }

  if (analysis.status === "error") {
    return (
      <div className="flex flex-col items-center justify-center py-16">
        <div className="rounded-full bg-red-100 p-4 mb-4">
          <Trash2 className="h-8 w-8 text-red-500" />
        </div>
        <p className="text-sm text-red-600 font-medium">Analysis failed</p>
        {analysis.summary && (
          <p className="mt-2 text-sm text-navy-600 max-w-md text-center">
            {analysis.summary}
          </p>
        )}
        <Button
          variant="danger"
          size="sm"
          className="mt-4"
          onClick={() => {
            deleteOne.mutate(id, {
              onSuccess: () => navigate("/analysis"),
            });
          }}
        >
          <Trash2 className="h-4 w-4 mr-1" />
          Delete
        </Button>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {analysis.overall_score !== null && (
        <ComplianceScore score={Number(analysis.overall_score)} />
      )}
      <GapAnalysisReport gaps={analysis.gaps} summary={analysis.summary} />
    </div>
  );
}

export default function Analysis() {
  const { id } = useParams<{ id: string }>();

  return (
    <div>
      <Header
        title={id ? "Compliance Analysis" : "Analyses"}
        description={
          id
            ? "Detailed compliance gap analysis"
            : "View all compliance analyses"
        }
      />
      {id ? <AnalysisDetail id={id} /> : <AnalysisList />}
    </div>
  );
}
