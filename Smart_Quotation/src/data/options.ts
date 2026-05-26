import type { Tier } from './tiers';

export type MaterialId =
  | 'commercial-ply'
  | 'mr-ply'
  | 'hdhmr'
  | 'bwp-ply'
  | 'premium-bwp';

export type FinishId =
  | 'basic-laminate'
  | 'branded-laminate'
  | 'premium-laminate'
  | 'acrylic'
  | 'pu'
  | 'veneer'
  | 'glass-profile'
  | 'fluted';

export type HardwareId =
  | 'economy'
  | 'standard-branded'
  | 'soft-close'
  | 'premium-imported';

export type MaterialOption = {
  id: MaterialId;
  label: string;
  /** Delta added to base rate per sq.ft */
  sqftDelta: number;
  swatch: string;
  hint: string;
};

export type FinishOption = {
  id: FinishId;
  label: string;
  sqftDelta: number;
  swatch: string;
  hint: string;
};

export type HardwareOption = {
  id: HardwareId;
  label: string;
  /** Delta added per hardware piece */
  pieceDelta: number;
  hint: string;
};

export const MATERIAL_OPTIONS: MaterialOption[] = [
  {
    id: 'commercial-ply',
    label: 'Commercial plywood',
    sqftDelta: 0,
    swatch: 'oak',
    hint: 'Cost-smart base for budget execution',
  },
  {
    id: 'mr-ply',
    label: 'MR plywood',
    sqftDelta: 100,
    swatch: 'oak',
    hint: 'Moisture resistant — bedrooms, living rooms',
  },
  {
    id: 'hdhmr',
    label: 'HDHMR board',
    sqftDelta: 200,
    swatch: 'walnut',
    hint: 'High density, low expansion — clean cuts',
  },
  {
    id: 'bwp-ply',
    label: 'BWP plywood',
    sqftDelta: 350,
    swatch: 'teak',
    hint: 'Boiling-water-proof — kitchens, baths',
  },
  {
    id: 'premium-bwp',
    label: 'Premium BWP plywood',
    sqftDelta: 500,
    swatch: 'teak',
    hint: 'Top-grade BWP, long life, premium core',
  },
];

export const FINISH_OPTIONS: FinishOption[] = [
  { id: 'basic-laminate', label: 'Basic laminate', sqftDelta: 0, swatch: 'matte', hint: 'Functional matte laminate' },
  { id: 'branded-laminate', label: 'Branded 1mm laminate', sqftDelta: 120, swatch: 'matte', hint: 'Quality branded laminate' },
  { id: 'premium-laminate', label: 'Premium laminate', sqftDelta: 220, swatch: 'gloss', hint: 'Designer textures and gloss' },
  { id: 'acrylic', label: 'Acrylic finish', sqftDelta: 450, swatch: 'gloss', hint: 'Mirror-grade gloss, vivid colour' },
  { id: 'pu', label: 'PU finish', sqftDelta: 650, swatch: 'pu', hint: 'Spray-painted PU, premium soft sheen' },
  { id: 'veneer', label: 'Veneer finish', sqftDelta: 750, swatch: 'veneer', hint: 'Natural wood veneer' },
  { id: 'glass-profile', label: 'Glass profile finish', sqftDelta: 850, swatch: 'glass', hint: 'Aluminium profile with glass insert' },
  { id: 'fluted', label: 'Fluted panel finish', sqftDelta: 350, swatch: 'fluted', hint: 'Vertical fluted texture panels' },
];

export const HARDWARE_OPTIONS: HardwareOption[] = [
  { id: 'economy', label: 'Economy hardware', pieceDelta: 0, hint: 'Basic hinges and channels' },
  { id: 'standard-branded', label: 'Standard branded hardware', pieceDelta: 8000, hint: 'Ebco / Godrej grade' },
  { id: 'soft-close', label: 'Soft-close hardware', pieceDelta: 18000, hint: 'Soft-close hinges and channels' },
  { id: 'premium-imported', label: 'Premium imported hardware', pieceDelta: 35000, hint: 'Hettich / Hafele / Blum' },
];

export const TIER_DEFAULT_MATERIAL: Record<Tier, MaterialId> = {
  essential: 'commercial-ply',
  standard: 'hdhmr',
  premium: 'bwp-ply',
  luxury: 'premium-bwp',
};

export const TIER_DEFAULT_FINISH: Record<Tier, FinishId> = {
  essential: 'basic-laminate',
  standard: 'branded-laminate',
  premium: 'premium-laminate',
  luxury: 'acrylic',
};

export const TIER_DEFAULT_HARDWARE: Record<Tier, HardwareId> = {
  essential: 'economy',
  standard: 'standard-branded',
  premium: 'soft-close',
  luxury: 'premium-imported',
};

export function getMaterial(id: MaterialId): MaterialOption {
  return MATERIAL_OPTIONS.find((m) => m.id === id) ?? MATERIAL_OPTIONS[0];
}
export function getFinish(id: FinishId): FinishOption {
  return FINISH_OPTIONS.find((m) => m.id === id) ?? FINISH_OPTIONS[0];
}
export function getHardware(id: HardwareId): HardwareOption {
  return HARDWARE_OPTIONS.find((m) => m.id === id) ?? HARDWARE_OPTIONS[0];
}
