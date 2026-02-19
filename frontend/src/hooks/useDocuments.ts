import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { documentService } from "../services/documentService";

export function useDocuments() {
  return useQuery({
    queryKey: ["documents"],
    queryFn: documentService.list,
    refetchInterval: 5000,
  });
}

export function useDocument(id: string) {
  return useQuery({
    queryKey: ["documents", id],
    queryFn: () => documentService.get(id),
    enabled: !!id,
    refetchInterval: 3000,
  });
}

export function useUploadDocument() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: documentService.upload,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["documents"] }),
  });
}

export function useDocumentChapters(documentId: string) {
  return useQuery({
    queryKey: ["documents", documentId, "chapters"],
    queryFn: () => documentService.getChapters(documentId),
    enabled: !!documentId,
  });
}

export function useDeleteDocument() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: documentService.delete,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["documents"] }),
  });
}
