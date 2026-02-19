import Card, { CardBody } from "../ui/Card";

interface ComplianceScoreProps {
  score: number;
}

function getScoreColor(score: number): string {
  if (score >= 80) return "text-emerald-600";
  if (score >= 60) return "text-amber-600";
  return "text-red-600";
}

function getScoreBg(score: number): string {
  if (score >= 80) return "bg-emerald-50 border-emerald-200";
  if (score >= 60) return "bg-amber-50 border-amber-200";
  return "bg-red-50 border-red-200";
}

export default function ComplianceScore({ score }: ComplianceScoreProps) {
  return (
    <Card className={getScoreBg(score)}>
      <CardBody className="text-center py-8">
        <p className="text-sm font-medium text-navy-600 mb-2">
          Overall Compliance Score
        </p>
        <p className={`text-5xl font-bold ${getScoreColor(score)}`}>
          {score.toFixed(0)}%
        </p>
        <p className="text-sm text-navy-500 mt-2">
          {score >= 80
            ? "Good standing"
            : score >= 60
            ? "Needs attention"
            : "Critical gaps identified"}
        </p>
      </CardBody>
    </Card>
  );
}
