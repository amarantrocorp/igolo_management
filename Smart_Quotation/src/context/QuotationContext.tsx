import React, {
  createContext,
  useCallback,
  useContext,
  useMemo,
  useState,
} from 'react';
import type { RoomSlug } from '../data/rooms';
import { ROOMS } from '../data/rooms';
import type { LineItem } from '../domain/lineItem';

const STORAGE_KEY = 'smart-quotation-draft-v3';

export type ClientDetails = {
  name: string;
  phone: string;
  email: string;
};

export type PropertyDetails = {
  address: string;
  bhk: string;
  size: string;
};

export type PaymentMilestone = {
  id: string;
  label: string;
  pct: number;
};

export type QuotationMeta = {
  client: ClientDetails;
  property: PropertyDetails;
  discountPct: number;
  gstEnabled: boolean;
  gstPct: number;
  milestones: PaymentMilestone[];
  terms: string;
};

export type RoomBucket = {
  lineItems: LineItem[];
  completed: boolean;
};

type DraftShape = {
  rooms: Record<string, RoomBucket>;
  meta: QuotationMeta;
};

type QuotationContextValue = {
  rooms: Record<RoomSlug, RoomBucket>;
  meta: QuotationMeta;
  totalEstimate: number;
  configuredCount: number;
  completedCount: number;
  totalRooms: number;
  roomTotal: (slug: RoomSlug) => number;
  saveLineItem: (item: LineItem) => void;
  removeLineItem: (slug: RoomSlug, lineId: string) => void;
  getLineItem: (slug: RoomSlug, lineId: string) => LineItem | undefined;
  setRoomCompleted: (slug: RoomSlug, completed: boolean) => void;
  resetRoom: (slug: RoomSlug) => void;
  updateClient: (patch: Partial<ClientDetails>) => void;
  updateProperty: (patch: Partial<PropertyDetails>) => void;
  setDiscountPct: (pct: number) => void;
  setGstEnabled: (on: boolean) => void;
  setMilestones: (list: PaymentMilestone[]) => void;
  setTerms: (text: string) => void;
  saveDraft: () => void;
  resetAll: () => void;
  lastSavedAt: number | null;
};

const DEFAULT_META: QuotationMeta = {
  client: { name: '', phone: '', email: '' },
  property: { address: '', bhk: '3BHK', size: '' },
  discountPct: 0,
  gstEnabled: true,
  gstPct: 18,
  milestones: [
    { id: 'advance', label: 'Booking advance', pct: 40 },
    { id: 'production', label: 'On production start', pct: 40 },
    { id: 'handover', label: 'On handover', pct: 20 },
  ],
  terms: [
    'Quotation valid for 30 days from issue date.',
    'GST as applicable on the final invoiced amount.',
    'Site measurements taken at the time of installation override default sizes.',
    'Any change in scope after sign-off will be billed separately.',
    'Civil and electrical scope strictly as per quoted line items.',
  ].join('\n'),
};

function defaultRooms(): Record<RoomSlug, RoomBucket> {
  const init = {} as Record<RoomSlug, RoomBucket>;
  for (const r of ROOMS) {
    init[r.slug] = { lineItems: [], completed: false };
  }
  return init;
}

function isLineItem(value: unknown): value is LineItem {
  if (!value || typeof value !== 'object') return false;
  const v = value as Record<string, unknown>;
  return (
    typeof v.id === 'string' &&
    typeof v.roomSlug === 'string' &&
    typeof v.itemId === 'string' &&
    typeof v.itemTypeId === 'string' &&
    typeof v.finalPrice === 'number'
  );
}

function loadDraft(): { rooms: Record<RoomSlug, RoomBucket>; meta: QuotationMeta } | null {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw) as DraftShape;
    if (!parsed.rooms) return null;
    const rooms = defaultRooms();
    for (const r of ROOMS) {
      const bucket = parsed.rooms[r.slug];
      if (!bucket) continue;
      const items = Array.isArray(bucket.lineItems)
        ? (bucket.lineItems as unknown[]).filter(isLineItem)
        : [];
      rooms[r.slug] = {
        lineItems: items as LineItem[],
        completed: Boolean(bucket.completed),
      };
    }
    const meta: QuotationMeta = { ...DEFAULT_META, ...(parsed.meta ?? {}) };
    return { rooms, meta };
  } catch {
    return null;
  }
}

const QuotationContext = createContext<QuotationContextValue | null>(null);

export function QuotationProvider({ children }: { children: React.ReactNode }) {
  const initial = useMemo(() => loadDraft(), []);
  const [rooms, setRooms] = useState<Record<RoomSlug, RoomBucket>>(
    () => initial?.rooms ?? defaultRooms(),
  );
  const [meta, setMeta] = useState<QuotationMeta>(() => initial?.meta ?? DEFAULT_META);
  const [lastSavedAt, setLastSavedAt] = useState<number | null>(null);

  const roomTotal = useCallback(
    (slug: RoomSlug) =>
      (rooms[slug]?.lineItems ?? []).reduce((s, li) => s + li.finalPrice, 0),
    [rooms],
  );

  const saveLineItem = useCallback((item: LineItem) => {
    setRooms((prev) => {
      const bucket = prev[item.roomSlug] ?? { lineItems: [], completed: false };
      const idx = bucket.lineItems.findIndex((li) => li.id === item.id);
      const nextList = [...bucket.lineItems];
      if (idx >= 0) nextList[idx] = item;
      else nextList.push(item);
      return {
        ...prev,
        [item.roomSlug]: { ...bucket, lineItems: nextList },
      };
    });
  }, []);

  const removeLineItem = useCallback((slug: RoomSlug, lineId: string) => {
    setRooms((prev) => {
      const bucket = prev[slug];
      if (!bucket) return prev;
      return {
        ...prev,
        [slug]: {
          ...bucket,
          lineItems: bucket.lineItems.filter((li) => li.id !== lineId),
        },
      };
    });
  }, []);

  const getLineItem = useCallback(
    (slug: RoomSlug, lineId: string) =>
      rooms[slug]?.lineItems.find((li) => li.id === lineId),
    [rooms],
  );

  const setRoomCompleted = useCallback((slug: RoomSlug, completed: boolean) => {
    setRooms((prev) => ({
      ...prev,
      [slug]: { ...prev[slug], completed },
    }));
  }, []);

  const resetRoom = useCallback((slug: RoomSlug) => {
    setRooms((prev) => ({
      ...prev,
      [slug]: { lineItems: [], completed: false },
    }));
  }, []);

  const updateClient = useCallback((patch: Partial<ClientDetails>) => {
    setMeta((m) => ({ ...m, client: { ...m.client, ...patch } }));
  }, []);

  const updateProperty = useCallback((patch: Partial<PropertyDetails>) => {
    setMeta((m) => ({ ...m, property: { ...m.property, ...patch } }));
  }, []);

  const setDiscountPct = useCallback((pct: number) => {
    setMeta((m) => ({ ...m, discountPct: Math.max(0, Math.min(100, pct)) }));
  }, []);

  const setGstEnabled = useCallback((on: boolean) => {
    setMeta((m) => ({ ...m, gstEnabled: on }));
  }, []);

  const setMilestones = useCallback((list: PaymentMilestone[]) => {
    setMeta((m) => ({ ...m, milestones: list }));
  }, []);

  const setTerms = useCallback((text: string) => {
    setMeta((m) => ({ ...m, terms: text }));
  }, []);

  const saveDraft = useCallback(() => {
    const payload: DraftShape = { rooms, meta };
    localStorage.setItem(STORAGE_KEY, JSON.stringify(payload));
    setLastSavedAt(Date.now());
  }, [rooms, meta]);

  const resetAll = useCallback(() => {
    setRooms(defaultRooms());
    setMeta(DEFAULT_META);
    localStorage.removeItem(STORAGE_KEY);
    setLastSavedAt(null);
  }, []);

  const totalEstimate = useMemo(
    () =>
      ROOMS.reduce(
        (sum, r) =>
          sum + (rooms[r.slug]?.lineItems.reduce((s, li) => s + li.finalPrice, 0) ?? 0),
        0,
      ),
    [rooms],
  );

  const configuredCount = useMemo(
    () => ROOMS.filter((r) => (rooms[r.slug]?.lineItems.length ?? 0) > 0).length,
    [rooms],
  );

  const completedCount = useMemo(
    () => ROOMS.filter((r) => rooms[r.slug]?.completed).length,
    [rooms],
  );

  const value = useMemo<QuotationContextValue>(
    () => ({
      rooms,
      meta,
      totalEstimate,
      configuredCount,
      completedCount,
      totalRooms: ROOMS.length,
      roomTotal,
      saveLineItem,
      removeLineItem,
      getLineItem,
      setRoomCompleted,
      resetRoom,
      updateClient,
      updateProperty,
      setDiscountPct,
      setGstEnabled,
      setMilestones,
      setTerms,
      saveDraft,
      resetAll,
      lastSavedAt,
    }),
    [
      rooms,
      meta,
      totalEstimate,
      configuredCount,
      completedCount,
      roomTotal,
      saveLineItem,
      removeLineItem,
      getLineItem,
      setRoomCompleted,
      resetRoom,
      updateClient,
      updateProperty,
      setDiscountPct,
      setGstEnabled,
      setMilestones,
      setTerms,
      saveDraft,
      resetAll,
      lastSavedAt,
    ],
  );

  return <QuotationContext.Provider value={value}>{children}</QuotationContext.Provider>;
}

export function useQuotation() {
  const ctx = useContext(QuotationContext);
  if (!ctx) throw new Error('useQuotation must be used within QuotationProvider');
  return ctx;
}
