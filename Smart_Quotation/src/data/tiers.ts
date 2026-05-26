export type Tier = 'essential' | 'standard' | 'premium' | 'luxury';

export const TIER_ORDER: Tier[] = ['essential', 'standard', 'premium', 'luxury'];

export const TIER_LABEL: Record<Tier, string> = {
  essential: 'Essential',
  standard: 'Standard',
  premium: 'Premium',
  luxury: 'Luxury',
};

export const TIER_TAGLINE: Record<Tier, string> = {
  essential: 'Budget-friendly, simple, functional',
  standard: 'Best value for most homes',
  premium: 'Better finish, hardware, durability',
  luxury: 'Designer look, premium experience',
};

export const TIER_USE_CASE: Record<Tier, string> = {
  essential: 'Budget homes, rentals, basic execution',
  standard: 'Apartments needing good quality, controlled cost',
  premium: 'Own-use homes, mid-high budget',
  luxury: 'Villas, premium apartments, designer interiors',
};

export function nextTier(t: Tier): Tier | null {
  const i = TIER_ORDER.indexOf(t);
  return i >= 0 && i < TIER_ORDER.length - 1 ? TIER_ORDER[i + 1] : null;
}
