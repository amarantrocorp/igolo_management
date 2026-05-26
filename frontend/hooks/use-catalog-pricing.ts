import { useQuery } from "@tanstack/react-query"
import api from "@/lib/api"
import type { CatalogPricingMap } from "@/types/quote-wizard"

interface WizardPricingResponse {
  pricing_map: CatalogPricingMap
}

async function fetchWizardPricing(): Promise<WizardPricingResponse> {
  const resp = await api.get<WizardPricingResponse>("/quotes/wizard-pricing")
  return resp.data
}

export function useCatalogPricing() {
  return useQuery({
    queryKey: ["catalog-wizard-pricing"],
    queryFn: fetchWizardPricing,
    staleTime: 10 * 60 * 1000, // 10 min — catalog data changes rarely
    retry: 1,
  })
}
