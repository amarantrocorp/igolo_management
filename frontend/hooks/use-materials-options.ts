import { useQuery } from "@tanstack/react-query"
import api from "@/lib/api"
import type { RoomMaterialsOptions } from "@/types/quote-wizard"

async function fetchMaterialsOptions(): Promise<RoomMaterialsOptions> {
  const resp = await api.get<RoomMaterialsOptions>("/catalog/materials-options")
  return resp.data
}

export function useMaterialsOptions() {
  return useQuery({
    queryKey: ["catalog-materials-options"],
    queryFn: fetchMaterialsOptions,
    staleTime: 10 * 60 * 1000,
    retry: 1,
  })
}
