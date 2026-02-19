import Header from "../components/layout/Header";
import UploadDropzone from "../components/documents/UploadDropzone";
import DocumentList from "../components/documents/DocumentList";

export default function Documents() {
  return (
    <div>
      <Header
        title="Documents"
        description="Upload and manage your operations manuals"
      />
      <div className="space-y-6">
        <UploadDropzone />
        <DocumentList />
      </div>
    </div>
  );
}
