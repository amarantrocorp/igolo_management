import type { ItemTypeDefinition } from '../data/catalog';
import type { Tier } from '../data/tiers';
import { TIER_ORDER } from '../data/tiers';
import {
  getFinish,
  getHardware,
  getMaterial,
  TIER_DEFAULT_FINISH,
  TIER_DEFAULT_HARDWARE,
  TIER_DEFAULT_MATERIAL,
} from '../data/options';
import type { FinishId, HardwareId, MaterialId } from '../data/options';
import { getAddOn, getAddOnUnitPrice } from '../data/addOns';
import type { AddOnSelection, LineItemDimensions } from '../domain/lineItem';

export type PriceBreakdown = {
  basePrice: number;
  materialImpact: number;
  finishImpact: number;
  hardwareImpact: number;
  addOnsTotal: number;
  finalPrice: number;
  surfaceSqft: number;
  hardwarePieces: number;
};

export function surfaceSqftOf(
  type: ItemTypeDefinition,
  dim: LineItemDimensions,
): number {
  switch (dim.calcMode) {
    case 'sqft':
      return Math.max(0, dim.width * dim.height);
    case 'runft':
      return Math.max(0, dim.length * (type.surfaceSqftPerRunft ?? 4));
    case 'fixed':
      return (type.fixedSurfaceSqft ?? 0) * Math.max(1, dim.quantity);
  }
}

export function hardwarePiecesOf(dim: LineItemDimensions): number {
  switch (dim.calcMode) {
    case 'sqft':
      return 1;
    case 'runft':
      return Math.max(1, Math.round(dim.length));
    case 'fixed':
      return Math.max(1, dim.quantity);
  }
}

export function baseRateOfTier(type: ItemTypeDefinition, tier: Tier): number {
  return type.tierPricing[tier].amount;
}

export function defaultBasePrice(type: ItemTypeDefinition, tier: Tier): number {
  const rate = baseRateOfTier(type, tier);
  switch (type.calcMode) {
    case 'sqft': {
      const w = type.defaults.width ?? 1;
      const h = type.defaults.height ?? 1;
      return Math.round(rate * w * h);
    }
    case 'runft': {
      const l = type.defaults.length ?? 1;
      return Math.round(rate * l);
    }
    case 'fixed':
      return rate;
  }
}

export function computePrice(args: {
  type: ItemTypeDefinition;
  tier: Tier;
  dim: LineItemDimensions;
  materialId: MaterialId;
  finishId: FinishId;
  hardwareId: HardwareId;
  addOns: AddOnSelection[];
}): PriceBreakdown {
  const rate = baseRateOfTier(args.type, args.tier);
  const surfaceSqft = surfaceSqftOf(args.type, args.dim);
  const hardwarePieces = hardwarePiecesOf(args.dim);

  let basePrice = 0;
  switch (args.dim.calcMode) {
    case 'sqft':
      basePrice = Math.round(rate * surfaceSqft);
      break;
    case 'runft':
      basePrice = Math.round(rate * args.dim.length);
      break;
    case 'fixed':
      basePrice = rate * Math.max(1, args.dim.quantity);
      break;
  }

  let materialImpact = 0;
  let finishImpact = 0;
  let hardwareImpact = 0;

  if (!args.type.hideBuildOptions) {
    const material = getMaterial(args.materialId);
    const finish = getFinish(args.finishId);
    const hardware = getHardware(args.hardwareId);
    const includedMaterial = getMaterial(TIER_DEFAULT_MATERIAL[args.tier]);
    const includedFinish = getFinish(TIER_DEFAULT_FINISH[args.tier]);
    const includedHardware = getHardware(TIER_DEFAULT_HARDWARE[args.tier]);

    // Package base rates already include that tier's default material, finish,
    // and hardware. Only charge the delta above (or credit below) the selected
    // tier's included specification.
    materialImpact = Math.round((material.sqftDelta - includedMaterial.sqftDelta) * surfaceSqft);
    finishImpact = Math.round((finish.sqftDelta - includedFinish.sqftDelta) * surfaceSqft);
    hardwareImpact = Math.round((hardware.pieceDelta - includedHardware.pieceDelta) * hardwarePieces);
  }

  const addOnsTotal = args.addOns.reduce((sum, sel) => {
    const def = getAddOn(sel.id);
    if (!def) return sum;
    return sum + Math.round(getAddOnUnitPrice(def, args.tier) * Math.max(0, sel.units));
  }, 0);

  const finalPrice =
    basePrice + materialImpact + finishImpact + hardwareImpact + addOnsTotal;

  return {
    basePrice,
    materialImpact,
    finishImpact,
    hardwareImpact,
    addOnsTotal,
    finalPrice,
    surfaceSqft,
    hardwarePieces,
  };
}

export type TierAlert = {
  level: 'near' | 'crossed';
  nextTier: Tier;
  nextTierBasePrice: number;
};

/**
 * Compare the current custom configuration's final price against the *default*
 * price of the next tier. Returns an alert if the custom price is at least 90%
 * of the next tier base price (`near`) or exceeds it (`crossed`).
 */
export function tierAlert(args: {
  type: ItemTypeDefinition;
  currentTier: Tier;
  customFinalPrice: number;
  dim: LineItemDimensions;
}): TierAlert | null {
  const idx = TIER_ORDER.indexOf(args.currentTier);
  if (idx < 0 || idx >= TIER_ORDER.length - 1) return null;
  const next = TIER_ORDER[idx + 1];

  // Compute next tier's *default* price at the same dimensions, with tier
  // default material/finish/hardware and no add-ons. This is the apples-to-
  // apples reference point.
  const ref = computePrice({
    type: args.type,
    tier: next,
    dim: args.dim,
    materialId: TIER_DEFAULT_MATERIAL[next],
    finishId: TIER_DEFAULT_FINISH[next],
    hardwareId: TIER_DEFAULT_HARDWARE[next],
    addOns: [],
  });

  if (args.customFinalPrice >= ref.finalPrice) {
    return { level: 'crossed', nextTier: next, nextTierBasePrice: ref.finalPrice };
  }
  if (args.customFinalPrice >= 0.9 * ref.finalPrice) {
    return { level: 'near', nextTier: next, nextTierBasePrice: ref.finalPrice };
  }
  return null;
}
