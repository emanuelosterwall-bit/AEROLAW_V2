export interface GapItem {
  id: string;
  document_section: string | null;
  regulation_reference: string | null;
  status: "compliant" | "partially_compliant" | "non_compliant" | "not_addressed";
  risk_level: "high" | "medium" | "low";
  gap_description: string | null;
  recommendation: string | null;
  chapter_group: string | null;
  created_at: string;
}

export interface Analysis {
  id: string;
  document_id: string;
  status: "running" | "completed" | "error";
  chapter_key: string | null;
  overall_score: number | null;
  summary: string | null;
  created_at: string;
  completed_at: string | null;
  gaps: GapItem[];
}

export interface AnalysisListResponse {
  analyses: Analysis[];
  total: number;
}
