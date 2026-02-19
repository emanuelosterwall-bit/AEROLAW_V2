import { api } from "../config/api";
import type { Analysis, AnalysisListResponse } from "../types/analysis";

export const analysisService = {
  async list(): Promise<AnalysisListResponse> {
    const { data } = await api.get("/analysis");
    return data;
  },

  async get(id: string): Promise<Analysis> {
    const { data } = await api.get(`/analysis/${id}`);
    return data;
  },

  async create(documentId: string, chapterKey?: string): Promise<Analysis> {
    const { data } = await api.post("/analysis", {
      document_id: documentId,
      chapter_key: chapterKey ?? null,
    });
    return data;
  },

  async delete(id: string): Promise<void> {
    await api.delete(`/analysis/${id}`);
  },

  async deleteAll(): Promise<void> {
    await api.delete("/analysis");
  },
};
