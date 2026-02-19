import { FileText } from "lucide-react";
import { useDocuments, useDeleteDocument } from "../../hooks/useDocuments";
import { useNavigate } from "react-router-dom";
import DocumentCard from "./DocumentCard";
import EmptyState from "../ui/EmptyState";
import Spinner from "../ui/Spinner";

export default function DocumentList() {
  const { data, isLoading } = useDocuments();
  const deleteMutation = useDeleteDocument();
  const navigate = useNavigate();

  if (isLoading) {
    return (
      <div className="flex justify-center py-12">
        <Spinner size="lg" />
      </div>
    );
  }

  if (!data?.documents.length) {
    return (
      <EmptyState
        icon={<FileText className="h-12 w-12" />}
        title="No documents uploaded"
        description="Upload your operations manual (OM-A, OM-B) to get started with compliance analysis."
      />
    );
  }

  const handleAnalyze = (docId: string) => {
    navigate(`/documents/${docId}`);
  };

  return (
    <div className="space-y-3">
      {data.documents.map((doc) => (
        <DocumentCard
          key={doc.id}
          document={doc}
          onDelete={(id) => deleteMutation.mutate(id)}
          onAnalyze={handleAnalyze}
        />
      ))}
    </div>
  );
}
