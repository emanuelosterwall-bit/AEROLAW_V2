import { useQuery } from "@tanstack/react-query";
import { regulationService } from "../services/regulationService";

export function useRegulations() {
  return useQuery({
    queryKey: ["regulations"],
    queryFn: regulationService.list,
  });
}

export function useRegulation(id: string) {
  return useQuery({
    queryKey: ["regulations", id],
    queryFn: () => regulationService.get(id),
    enabled: !!id,
  });
}
