import { useParams, Link, useNavigate } from "react-router-dom";
import { useDocument, useDocumentChapters } from "../hooks/useDocuments";
import { useCreateAnalysis } from "../hooks/useAnalysis";
import Header from "../components/layout/Header";
import Card, { CardBody } from "../components/ui/Card";
import Button from "../components/ui/Button";
import Spinner from "../components/ui/Spinner";
import Badge from "../components/ui/Badge";
import { ArrowLeft, FileText, Search } from "lucide-react";

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export default function DocumentDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { data: doc, isLoading: docLoading } = useDocument(id!);
  const { data: chapterData, isLoading: chaptersLoading } =
    useDocumentChapters(id!);
  const createAnalysis = useCreateAnalysis();

  if (docLoading || !doc) {
    return (
      <div className="flex justify-center py-12">
        <Spinner size="lg" />
      </div>
    );
  }

  const handleAnalyzeChapter = async (chapterKey: string) => {
    const analysis = await createAnalysis.mutateAsync({
      documentId: doc.id,
      chapterKey,
    });
    navigate(`/analysis/${analysis.id}`);
  };

  return (
    <div>
      <Header
        title={doc.original_name}
        description="Select a chapter to analyze"
        action={
          <Link to="/documents">
            <Button variant="ghost" size="sm">
              <ArrowLeft className="h-4 w-4 mr-1" />
              Back
            </Button>
          </Link>
        }
      />

      {/* Document info */}
      <Card className="mb-6">
        <CardBody className="flex items-center gap-4">
          <div className="p-2 bg-navy-50 rounded-lg">
            <FileText className="h-6 w-6 text-navy-600" />
          </div>
          <div className="flex items-center gap-4">
            <span className="text-sm text-navy-600">
              {formatBytes(doc.file_size_bytes)}
            </span>
            <span className="text-sm text-navy-600">
              {doc.chunk_count} chunks
            </span>
            <Badge variant="success">{doc.status}</Badge>
          </div>
        </CardBody>
      </Card>

      {/* Chapter list */}
      <h2 className="text-lg font-semibold text-navy-800 mb-3">Chapters</h2>

      {chaptersLoading ? (
        <div className="flex justify-center py-8">
          <Spinner size="lg" />
        </div>
      ) : !chapterData?.chapters.length ? (
        <Card>
          <CardBody>
            <p className="text-sm text-navy-500 text-center">
              No chapters detected in this document.
            </p>
          </CardBody>
        </Card>
      ) : (
        <div className="space-y-2">
          {chapterData.chapters.map((chapter) => (
            <Card
              key={chapter.key}
              className="hover:border-navy-300 transition-colors"
            >
              <CardBody className="flex items-center justify-between">
                <div>
                  <p className="font-medium text-navy-800">{chapter.title}</p>
                  <div className="flex items-center gap-3 mt-1">
                    <span className="text-xs text-navy-500">
                      {chapter.chunk_count} chunks
                    </span>
                    <span className="text-xs text-navy-500">
                      ~{(chapter.estimated_tokens / 1000).toFixed(1)}k tokens
                    </span>
                  </div>
                </div>
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={() => handleAnalyzeChapter(chapter.key)}
                  disabled={createAnalysis.isPending}
                >
                  <Search className="h-4 w-4 mr-1" />
                  Analyze
                </Button>
              </CardBody>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
