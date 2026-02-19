import Badge from "../ui/Badge";

interface RiskBadgeProps {
  level: "high" | "medium" | "low";
}

const riskVariant = {
  high: "danger" as const,
  medium: "warning" as const,
  low: "success" as const,
};

export default function RiskBadge({ level }: RiskBadgeProps) {
  return (
    <Badge variant={riskVariant[level]}>
      {level.charAt(0).toUpperCase() + level.slice(1)} Risk
    </Badge>
  );
}
