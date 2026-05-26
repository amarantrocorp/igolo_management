import type { Tier } from './tiers';

export type AddOnKind = 'piece' | 'sqft' | 'runft';

export type AddOnDefinition = {
  id: string;
  label: string;
  kind: AddOnKind;
  priceByTier: Record<Tier, number>;
  defaultUnits: number;
  minUnits: number;
  step: number;
  hint?: string;
};

const tierPrices = (
  essential: number,
  standard: number,
  premium: number,
  luxury: number,
): Record<Tier, number> => ({ essential, standard, premium, luxury });

export const ADD_ONS: AddOnDefinition[] = [
  { id: 'loft', label: 'Loft storage', kind: 'sqft', priceByTier: tierPrices(950, 1150, 1450, 1850), defaultUnits: 20, minUnits: 5, step: 1, hint: 'Tier price / sq.ft' },
  { id: 'mirror-shutter', label: 'Mirror shutter', kind: 'sqft', priceByTier: tierPrices(450, 650, 900, 1300), defaultUnits: 20, minUnits: 4, step: 1, hint: 'Tier price / sq.ft' },
  { id: 'extra-drawer', label: 'Extra drawer', kind: 'piece', priceByTier: tierPrices(4500, 6500, 9500, 14000), defaultUnits: 2, minUnits: 1, step: 1, hint: 'Tier price each' },
  { id: 'lock', label: 'Lock', kind: 'piece', priceByTier: tierPrices(1200, 1500, 2000, 2500), defaultUnits: 1, minUnits: 1, step: 1, hint: 'Tier price each' },
  { id: 'profile-light', label: 'Profile light', kind: 'runft', priceByTier: tierPrices(850, 1200, 1800, 2800), defaultUnits: 10, minUnits: 2, step: 1, hint: 'Tier price / running ft' },
  { id: 'sensor-light', label: 'Sensor light', kind: 'piece', priceByTier: tierPrices(1500, 2200, 3000, 3500), defaultUnits: 1, minUnits: 1, step: 1, hint: 'Tier price each' },
  { id: 'handleless-profile', label: 'Handleless profile', kind: 'runft', priceByTier: tierPrices(650, 850, 1200, 1800), defaultUnits: 10, minUnits: 2, step: 1, hint: 'Tier price / running ft' },
  { id: 'soft-close-upgrade', label: 'Soft-close upgrade', kind: 'piece', priceByTier: tierPrices(18000, 18000, 25000, 35000), defaultUnits: 1, minUnits: 1, step: 1, hint: 'Tier price per item/package' },
  { id: 'extra-shelf', label: 'Extra shelf', kind: 'piece', priceByTier: tierPrices(1200, 1500, 2000, 2500), defaultUnits: 2, minUnits: 1, step: 1, hint: 'Tier price each' },
  { id: 'glass-shutter', label: 'Glass shutter', kind: 'sqft', priceByTier: tierPrices(600, 850, 1200, 1800), defaultUnits: 20, minUnits: 4, step: 1, hint: 'Tier price / sq.ft' },
  { id: 'backlit-mirror', label: 'Backlit mirror', kind: 'piece', priceByTier: tierPrices(8000, 15000, 28000, 45000), defaultUnits: 1, minUnits: 1, step: 1, hint: 'Tier price each' },
  { id: 'cnc-jaali-panel', label: 'CNC / Jaali panel', kind: 'sqft', priceByTier: tierPrices(650, 950, 1400, 2200), defaultUnits: 20, minUnits: 4, step: 1, hint: 'Tier price / sq.ft' },
  // Electrical / lighting
  { id: 'basic-light-point', label: 'Light point', kind: 'piece', priceByTier: tierPrices(900, 1300, 1800, 2500), defaultUnits: 4, minUnits: 1, step: 1, hint: 'Tier price each' },
  { id: 'premium-light-point', label: 'Spot light supply + fixing', kind: 'piece', priceByTier: tierPrices(650, 1000, 1600, 2500), defaultUnits: 2, minUnits: 1, step: 1, hint: 'Tier price each' },
  { id: 'strip-light', label: 'Strip light', kind: 'runft', priceByTier: tierPrices(450, 650, 950, 1400), defaultUnits: 10, minUnits: 2, step: 1, hint: 'Tier price / running ft' },
  { id: 'fan-point', label: 'Fan point', kind: 'piece', priceByTier: tierPrices(1200, 1600, 2200, 3000), defaultUnits: 1, minUnits: 1, step: 1, hint: 'Tier price each' },
  { id: 'switchboard-point', label: 'Switchboard point', kind: 'piece', priceByTier: tierPrices(1800, 2500, 3500, 5000), defaultUnits: 4, minUnits: 1, step: 1, hint: 'Tier price each' },
  // Kitchen accessories
  { id: 'cutlery-tray', label: 'Cutlery tray', kind: 'piece', priceByTier: tierPrices(5000, 8000, 12000, 18000), defaultUnits: 1, minUnits: 1, step: 1, hint: 'Tier price each' },
  { id: 'bottle-pullout', label: 'Bottle pull-out', kind: 'piece', priceByTier: tierPrices(8000, 14000, 22000, 35000), defaultUnits: 1, minUnits: 1, step: 1, hint: 'Tier price each' },
  { id: 'tandem-drawer', label: 'Tandem drawer', kind: 'piece', priceByTier: tierPrices(12000, 20000, 32000, 48000), defaultUnits: 2, minUnits: 1, step: 1, hint: 'Tier price each' },
  { id: 'corner-unit', label: 'Corner unit', kind: 'piece', priceByTier: tierPrices(18000, 30000, 48000, 75000), defaultUnits: 1, minUnits: 1, step: 1, hint: 'Tier price each' },
  { id: 'tall-unit', label: 'Tall unit', kind: 'piece', priceByTier: tierPrices(45000, 70000, 105000, 160000), defaultUnits: 1, minUnits: 1, step: 1, hint: 'Tier price each' },
  { id: 'pantry-unit', label: 'Pantry unit', kind: 'piece', priceByTier: tierPrices(38000, 60000, 95000, 145000), defaultUnits: 1, minUnits: 1, step: 1, hint: 'Tier price each' },
  { id: 'under-sink-unit', label: 'Under-sink unit', kind: 'piece', priceByTier: tierPrices(10000, 16000, 28000, 42000), defaultUnits: 1, minUnits: 1, step: 1, hint: 'Tier price each' },
  { id: 'profile-shutter', label: 'Profile shutter upgrade', kind: 'sqft', priceByTier: tierPrices(450, 650, 950, 1400), defaultUnits: 30, minUnits: 5, step: 1, hint: 'Tier price / sq.ft' },
  { id: 'quartz-countertop', label: 'Quartz countertop upgrade', kind: 'sqft', priceByTier: tierPrices(450, 650, 900, 1200), defaultUnits: 30, minUnits: 5, step: 1, hint: 'Indicative extra / sq.ft' },
];

export function getAddOn(id: string): AddOnDefinition | undefined {
  return ADD_ONS.find((a) => a.id === id);
}

export function getAddOnUnitPrice(addOn: AddOnDefinition, tier: Tier): number {
  return addOn.priceByTier[tier];
}
