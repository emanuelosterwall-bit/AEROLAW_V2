import type { GapItem as GapItemType } from "../../types/analysis";
import Badge from "../ui/Badge";
import RiskBadge from "./RiskBadge";

interface GapItemProps {
  gap: GapItemType;
}

const statusVariant = {
  compliant: "success" as const,
  partially_compliant: "warning" as const,
  non_compliant: "danger" as const,
  not_addressed: "default" as const,
};

const statusLabel = {
  compliant: "Compliant",
  partially_compliant: "Partially Compliant",
  non_compliant: "Non-Compliant",
  not_addressed: "Not Addressed",
};

export default function GapItem({ gap }: GapItemProps) {
  return (
    <div className="p-4 border border-navy-100 rounded-lg">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <Badge variant={statusVariant[gap.status]}>
            {statusLabel[gap.status]}
          </Badge>
          <RiskBadge level={gap.risk_level} />
        </div>
        {gap.regulation_reference && (
          <span className="text-xs font-mono text-navy-500">
            {gap.regulation_reference}
          </span>
        )}
      </div>

      {gap.document_section && (
        <p className="text-sm font-medium text-navy-800 mb-1">
          {gap.document_section}
        </p>
      )}

      {gap.gap_description && (
        <p className="text-sm text-navy-600 mb-2">{gap.gap_description}</p>
      )}

      {gap.recommendation && (
        <div className="mt-2 p-3 bg-navy-50 rounded-lg">
          <p className="text-xs font-medium text-navy-700 mb-1">
            Recommendation
          </p>
          <p className="text-sm text-navy-600">{gap.recommendation}</p>
        </div>
      )}
    </div>
  );
}
