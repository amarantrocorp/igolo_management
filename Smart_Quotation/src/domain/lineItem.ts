import type { Tier } from '../data/tiers';
import type { RoomSlug } from '../data/rooms';
import type { MaterialId, FinishId, HardwareId } from '../data/options';

export type LineItemDimensions =
  | { calcMode: 'sqft'; width: number; height: number }
  | { calcMode: 'runft'; length: number }
  | { calcMode: 'fixed'; quantity: number };

export type AddOnSelection = {
  id: string;
  units: number;
};

export type LineItem = {
  id: string;
  roomSlug: RoomSlug;
  itemId: string;
  itemTypeId: string;
  itemLabel: string;
  itemTypeLabel: string;
  baseTier: Tier;
  /** Final package label e.g. "Custom Essential" or "Standard" */
  packageName: string;
  dimensions: LineItemDimensions;
  materialId: MaterialId;
  finishId: FinishId;
  hardwareId: HardwareId;
  addOns: AddOnSelection[];
  notes: string;
  // Computed
  basePrice: number;
  materialImpact: number;
  finishImpact: number;
  hardwareImpact: number;
  addOnsTotal: number;
  finalPrice: number;
  surfaceSqft: number;
  savedAt: number;
};
