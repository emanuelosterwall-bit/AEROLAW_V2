import { BookOpen } from "lucide-react";
import { useRegulations } from "../hooks/useRegulations";
import Header from "../components/layout/Header";
import Card, { CardBody } from "../components/ui/Card";
import Badge from "../components/ui/Badge";
import EmptyState from "../components/ui/EmptyState";
import Spinner from "../components/ui/Spinner";

export default function Regulations() {
  const { data, isLoading } = useRegulations();

  return (
    <div>
      <Header
        title="Regulations"
        description="Browse loaded EASA regulations"
      />

      {isLoading ? (
        <div className="flex justify-center py-12">
          <Spinner size="lg" />
        </div>
      ) : !data?.regulations.length ? (
        <EmptyState
          icon={<BookOpen className="h-12 w-12" />}
          title="No regulations loaded"
          description="EASA regulations will appear here once they are loaded into the system."
        />
      ) : (
        <div className="space-y-3">
          {data.regulations.map((reg) => (
            <Card key={reg.id}>
              <CardBody className="flex items-center justify-between">
                <div>
                  <p className="font-medium text-navy-800">{reg.name}</p>
                  <div className="flex items-center gap-3 mt-1">
                    {reg.short_name && (
                      <Badge>{reg.short_name}</Badge>
                    )}
                    {reg.version && (
                      <span className="text-xs text-navy-500">
                        v{reg.version}
                      </span>
                    )}
                    {reg.effective_date && (
                      <span className="text-xs text-navy-500">
                        Effective:{" "}
                        {new Date(reg.effective_date).toLocaleDateString()}
                      </span>
                    )}
                  </div>
                </div>
              </CardBody>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
