import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { analysisService } from "../services/analysisService";

export function useAnalyses() {
  return useQuery({
    queryKey: ["analyses"],
    queryFn: analysisService.list,
  });
}

export function useAnalysis(id: string) {
  return useQuery({
    queryKey: ["analyses", id],
    queryFn: () => analysisService.get(id),
    enabled: !!id,
    refetchInterval: (query) =>
      query.state.data?.status === "running" ? 3000 : false,
  });
}

export function useCreateAnalysis() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ documentId, chapterKey }: { documentId: string; chapterKey?: string }) =>
      analysisService.create(documentId, chapterKey),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["analyses"] }),
  });
}

export function useDeleteAnalysis() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: analysisService.delete,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["analyses"] }),
  });
}

export function useDeleteAllAnalyses() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: analysisService.deleteAll,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["analyses"] }),
  });
}
