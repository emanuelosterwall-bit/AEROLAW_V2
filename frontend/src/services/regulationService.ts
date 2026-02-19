import { api } from "../config/api";
import type { Regulation, RegulationListResponse } from "../types/regulation";

export const regulationService = {
  async list(): Promise<RegulationListResponse> {
    const { data } = await api.get("/regulations");
    return data;
  },

  async get(id: string): Promise<Regulation> {
    const { data } = await api.get(`/regulations/${id}`);
    return data;
  },

  async search(query: string): Promise<Regulation[]> {
    const { data } = await api.get(`/regulations/search?q=${encodeURIComponent(query)}`);
    return data;
  },
};
