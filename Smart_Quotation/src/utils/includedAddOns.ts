import type { AddOnDefinition } from '../data/addOns';
import type { ItemTypeDefinition } from '../data/catalog';
import type { Tier } from '../data/tiers';
import { TIER_DEFAULT_HARDWARE, getHardware } from '../data/options';

function includesAny(text: string, words: string[]): boolean {
  return words.some((word) => text.includes(word));
}

function packageText(type: ItemTypeDefinition, tier: Tier): string {
  return `${type.tierPricing[tier].defaultConfig} ${type.description}`.toLowerCase();
}

export function isAddOnIncludedInTier(
  addOn: AddOnDefinition,
  type: ItemTypeDefinition,
  tier: Tier,
): boolean {
  const text = packageText(type, tier);
  const defaultHardware = getHardware(TIER_DEFAULT_HARDWARE[tier]);
  const hardwareText = `${defaultHardware.label} ${defaultHardware.hint}`.toLowerCase();

  switch (addOn.id) {
    case 'profile-light':
      return includesAny(text, ['profile light', 'profile lighting', 'lighting', 'light', 'led', 'backlit']);
    case 'sensor-light':
      return includesAny(text, ['sensor', 'motion', 'smart light', 'smart lighting']);
    case 'soft-close-upgrade':
      return includesAny(text, ['soft-close', 'soft close']) || includesAny(hardwareText, ['soft-close', 'soft close', 'premium imported']);
    case 'extra-drawer':
      return includesAny(text, ['drawer']);
    case 'extra-shelf':
      return includesAny(text, ['shelf']);
    case 'lock':
      return includesAny(text, ['lock']);
    case 'loft':
      return includesAny(text, ['loft']);
    case 'mirror-shutter':
      return includesAny(text, ['mirror shutter']);
    case 'handleless-profile':
      return includesAny(text, ['handleless', 'handle less']);
    case 'glass-shutter':
      return includesAny(text, ['glass shutter']);
    case 'backlit-mirror':
      return includesAny(text, ['backlit mirror']);
    case 'cnc-jaali-panel':
      return includesAny(text, ['cnc', 'jaali']);
    case 'cutlery-tray':
      return includesAny(text, ['cutlery']);
    case 'bottle-pullout':
      return includesAny(text, ['bottle pullout', 'bottle pull-out']);
    case 'tandem-drawer':
      return includesAny(text, ['tandem']);
    case 'corner-unit':
      return includesAny(text, ['corner']);
    case 'tall-unit':
      return includesAny(text, ['tall unit']);
    case 'pantry-unit':
      return includesAny(text, ['pantry']);
    case 'under-sink-unit':
      return includesAny(text, ['under sink', 'under-sink']);
    case 'profile-shutter':
      return includesAny(text, ['profile shutter']);
    case 'quartz-countertop':
      return includesAny(text, ['quartz']);
    default:
      return false;
  }
}

export function availableAddOnsForTier(
  addOns: AddOnDefinition[],
  type: ItemTypeDefinition,
  tier: Tier,
): AddOnDefinition[] {
  return addOns.filter(
    (addOn) =>
      type.editable.some((slot) => slot.kind === 'addon' && slot.addOnId === addOn.id) &&
      !isAddOnIncludedInTier(addOn, type, tier),
  );
}
