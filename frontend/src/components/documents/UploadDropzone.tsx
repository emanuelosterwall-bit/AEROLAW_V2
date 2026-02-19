import { useCallback } from "react";
import { useDropzone } from "react-dropzone";
import { Upload } from "lucide-react";
import { useUploadDocument } from "../../hooks/useDocuments";
import Spinner from "../ui/Spinner";

export default function UploadDropzone() {
  const upload = useUploadDocument();

  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      acceptedFiles.forEach((file) => upload.mutate(file));
    },
    [upload]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      "application/pdf": [".pdf"],
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        [".docx"],
    },
    maxSize: 50 * 1024 * 1024,
  });

  return (
    <div
      {...getRootProps()}
      className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-colors ${
        isDragActive
          ? "border-navy-500 bg-navy-50"
          : "border-navy-200 hover:border-navy-400 hover:bg-navy-50/50"
      }`}
    >
      <input {...getInputProps()} />
      {upload.isPending ? (
        <div className="flex flex-col items-center gap-2">
          <Spinner size="lg" />
          <p className="text-sm text-navy-600">Uploading...</p>
        </div>
      ) : (
        <div className="flex flex-col items-center gap-2">
          <Upload className="h-10 w-10 text-navy-400" />
          <p className="text-sm font-medium text-navy-700">
            {isDragActive
              ? "Drop your document here"
              : "Drag & drop your operations manual here"}
          </p>
          <p className="text-xs text-navy-500">
            PDF or DOCX, up to 50MB
          </p>
        </div>
      )}
    </div>
  );
}
