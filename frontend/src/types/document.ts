export interface Document {
  id: string;
  filename: string;
  original_name: string;
  file_type: string;
  file_size_bytes: number;
  document_type: string | null;
  status: "processing" | "ready" | "error";
  error_message: string | null;
  chunk_count: number;
  created_at: string;
  updated_at: string;
}

export interface DocumentListResponse {
  documents: Document[];
  total: number;
}

export interface ChapterInfo {
  key: string;
  title: string;
  chunk_count: number;
  estimated_tokens: number;
}

export interface ChapterListResponse {
  document_id: string;
  chapters: ChapterInfo[];
  total: number;
}
