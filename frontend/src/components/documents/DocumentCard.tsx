import { FileText, Trash2, ChevronRight } from "lucide-react";
import type { Document } from "../../types/document";
import Badge from "../ui/Badge";
import Button from "../ui/Button";
import Spinner from "../ui/Spinner";

interface DocumentCardProps {
  document: Document;
  onDelete: (id: string) => void;
  onAnalyze: (id: string) => void;
}

const statusVariant = {
  processing: "warning" as const,
  ready: "success" as const,
  error: "danger" as const,
};

const statusLabel = {
  processing: "Processing",
  ready: "Ready",
  error: "Error",
};

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export default function DocumentCard({
  document: doc,
  onDelete,
  onAnalyze,
}: DocumentCardProps) {
  return (
    <div className="flex items-center justify-between p-4 bg-white rounded-lg border border-navy-100 hover:border-navy-200 transition-colors">
      <div className="flex items-center gap-4">
        <div className="p-2 bg-navy-50 rounded-lg">
          <FileText className="h-6 w-6 text-navy-600" />
        </div>
        <div>
          <p className="font-medium text-navy-800">{doc.original_name}</p>
          <div className="flex items-center gap-3 mt-1">
            <span className="text-xs text-navy-500">
              {formatBytes(doc.file_size_bytes)}
            </span>
            <span className="text-xs text-navy-500">
              {doc.chunk_count} chunks
            </span>
            <Badge variant={statusVariant[doc.status]}>
              {doc.status === "processing" && (
                <Spinner size="sm" className="mr-1" />
              )}
              {statusLabel[doc.status]}
            </Badge>
          </div>
          {doc.error_message && (
            <p className="text-xs text-red-600 mt-1">{doc.error_message}</p>
          )}
        </div>
      </div>

      <div className="flex items-center gap-2">
        {doc.status === "ready" && (
          <Button
            variant="secondary"
            size="sm"
            onClick={() => onAnalyze(doc.id)}
          >
            <ChevronRight className="h-4 w-4 mr-1" />
            View Chapters
          </Button>
        )}
        <Button
          variant="ghost"
          size="sm"
          onClick={() => onDelete(doc.id)}
          className="text-red-500 hover:text-red-700 hover:bg-red-50"
        >
          <Trash2 className="h-4 w-4" />
        </Button>
      </div>
    </div>
  );
}
