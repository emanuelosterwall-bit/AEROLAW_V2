export interface Regulation {
  id: string;
  name: string;
  short_name: string | null;
  version: string | null;
  effective_date: string | null;
  source_url: string | null;
  created_at: string;
}

export interface RegulationListResponse {
  regulations: Regulation[];
  total: number;
}
