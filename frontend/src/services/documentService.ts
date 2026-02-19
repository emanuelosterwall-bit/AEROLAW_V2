import { api } from "../config/api";
import type { Document, DocumentListResponse, ChapterListResponse } from "../types/document";

export const documentService = {
  async list(): Promise<DocumentListResponse> {
    const { data } = await api.get("/documents");
    return data;
  },

  async get(id: string): Promise<Document> {
    const { data } = await api.get(`/documents/${id}`);
    return data;
  },

  async upload(file: File): Promise<Document> {
    const formData = new FormData();
    formData.append("file", file);
    const { data } = await api.post("/documents/upload", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    return data;
  },

  async getChapters(documentId: string): Promise<ChapterListResponse> {
    const { data } = await api.get(`/documents/${documentId}/chapters`);
    return data;
  },

  async delete(id: string): Promise<void> {
    await api.delete(`/documents/${id}`);
  },
};
