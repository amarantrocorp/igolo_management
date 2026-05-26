"use client"

import React, { useMemo, useState, useCallback, useEffect, useRef } from "react"
import { useQuery } from "@tanstack/react-query"
import {
  ArrowLeft, Check, CheckCircle2, ChevronDown, ChevronRight,
  ClipboardList, Ruler, Save, Trash2, Zap,
} from "lucide-react"

import { Button } from "@/components/ui/button"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select"
import { ROOM_DEFINITIONS } from "@/lib/quote-wizard-constants"
import api from "@/lib/api"
import type {
  RoomBuilderConfig, RoomBuilderItem, RoomBuilderSelection,
  RoomElectricalPlan, WizardSelectedRoom, WorkCategory, PlacementTag,
} from "@/types/quote-wizard"

// ─── DB types ─────────────────────────────────────────────────────────────────

interface DbRoomItem {
  id: string; room_ref_id: string; room_name: string | null
  item_name: string; description: string | null
  icon_name: string | null; display_order: number | null; variant_count: number
}
interface DbRoomItemVariant {
  id: string; room_item_id: string; item_name: string | null
  variant_name: string; description: string | null; pricing_type: string
  default_width_ft: number | null; default_height_ft: number | null
  essential_price: number | null; standard_price: number | null
  premium_price: number | null; luxury_price: number | null
}
interface WizardMaterial { id: string; material_name: string; tier: string; price_adjustment_per_sqft: number; is_base: boolean }
interface WizardFinish   { id: string; finish_name: string; price_adjustment_per_sqft: number; is_base: boolean }
interface WizardHardware { id: string; hardware_name: string; tier: string; price_adjustment_per_item: number; is_base: boolean }
interface WizardOptions  { materials: WizardMaterial[]; finishes: WizardFinish[]; hardware: WizardHardware[] }
interface DbItemAddon {
  id: string; addon_name: string; description: string | null; unit: string
  essential_price: number | null; standard_price: number | null
  premium_price: number | null; luxury_price: number | null
  display_order: number | null
}
interface DbGlobalAddon {
  id: string; addon_id: string; label: string; kind: string; hint: string | null
  essential_price: number | null; standard_price: number | null
  premium_price: number | null; luxury_price: number | null
  default_units: number | null; min_units: number | null; step: number | null
  display_order: number | null
}
type AddonMap = Record<string, { qty: number; unitPrice: number; name: string }>
type RoomAddonMap = Record<string, { qty: number; unitPrice: number; label: string; kind: string }>

// ─── State types ──────────────────────────────────────────────────────────────

type Tier = "essential" | "standard" | "premium" | "luxury"
interface VDims { w: number; h: number; d: number; qty: number }
interface ItemSpec { material: string; materialAdj: number; finish: string; finishAdj: number; hardware: string; hardwareAdj: number }
interface ItemSelection {
  itemId: string; itemName: string; variantId: string; variantName: string
  tier: Tier; price: number; pricingType: string
  width: number; height: number; depth: number; qty: number; area: number
  spec: ItemSpec; notes: string
  // For live price recalculation without needing the variant object
  baseTierPrice: number
  defaultWidthFt: number
  defaultHeightFt: number
  selectedAddons: AddonMap
  /** Auto-assigned spec for the tier — used as baseline for delta pricing */
  defaultSpec: ItemSpec
}
type View = "items" | "electrical" | "addons" | "review"

// ─── Tier config ──────────────────────────────────────────────────────────────

const TIERS: { key: Tier; label: string; activeBg: string; activeText: string; inactiveBorder: string; inactiveText: string }[] = [
  { key: "essential", label: "Essential", activeBg: "bg-slate-700",  activeText: "text-white", inactiveBorder: "border-slate-200", inactiveText: "text-slate-600"  },
  { key: "standard",  label: "Standard",  activeBg: "bg-blue-600",   activeText: "text-white", inactiveBorder: "border-blue-200",  inactiveText: "text-blue-600"   },
  { key: "premium",   label: "Premium",   activeBg: "bg-amber-500",  activeText: "text-white", inactiveBorder: "border-amber-200", inactiveText: "text-amber-600"  },
  { key: "luxury",    label: "Luxury",    activeBg: "bg-violet-600", activeText: "text-white", inactiveBorder: "border-violet-200",inactiveText: "text-violet-600" },
]

const TIER_FINISH_IDX: Record<Tier, number> = { essential: 0, standard: 1, premium: 3, luxury: 4 }
const TIER_MAT_TIER:   Record<Tier, string> = { essential: "essential", standard: "standard", premium: "premium", luxury: "luxury" }
const TIER_HW_TIER:    Record<Tier, string> = { essential: "economy", standard: "standard", premium: "soft_close", luxury: "premium" }

// ─── API ─────────────────────────────────────────────────────────────────────

const fetchRoomItems     = async (ref: string) => (await api.get<DbRoomItem[]>(`/catalog/rooms/${ref}/items`)).data
const fetchVariants      = async (id: string)  => (await api.get<DbRoomItemVariant[]>(`/catalog/room-items/${id}/variants`)).data
const fetchWizardOpts    = async ()             => (await api.get<WizardOptions>(`/catalog/wizard-options`)).data
const fetchAddons        = async (id: string)  => (await api.get<DbItemAddon[]>(`/catalog/room-items/${id}/addons`)).data
const fetchGlobalAddons  = async ()             => (await api.get<DbGlobalAddon[]>(`/catalog/addons`)).data

// ─── Helpers ─────────────────────────────────────────────────────────────────

const parseDim = (v: string) => { const n = Number(v); return Number.isFinite(n) && n > 0 ? n : 0 }

const fmt = (n: number) =>
  new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(n)

const fmtAdj = (n: number, unit: string) =>
  n === 0 ? "Included" : `${n > 0 ? "+" : ""}₹${Math.abs(n).toLocaleString("en-IN")} / ${unit}`

function calcPrice(base: number, v: DbRoomItemVariant, dims: VDims) {
  if (v.pricing_type !== "AREA") return Math.round(base) * dims.qty
  const defArea = (v.default_width_ft ?? 0) * (v.default_height_ft ?? 0)
  const actArea = dims.w * dims.h
  if (!defArea || !actArea) return Math.round(base) * dims.qty
  return Math.round(base * actArea / defArea) * dims.qty
}

/** Full price = base tier price (area-scaled) + spec upgrade delta + add-ons.
 *
 *  The tier price includes the auto-assigned (default) spec cost.
 *  If the user picks a different material/finish/hardware we add the delta:
 *    delta_per_sqft = (chosen.adj - default.adj) * area   (for AREA items)
 *    delta_per_item = (chosen.hwAdj - default.hwAdj) * qty
 */
function calcTotalPrice(
  baseTierPrice: number,
  pricingType: string,
  defaultArea: number,
  dims: VDims,
  spec: ItemSpec,
  defaultSpec: ItemSpec,
  addons: AddonMap,
): number {
  const actArea = dims.w > 0 && dims.h > 0 ? dims.w * dims.h : 0
  let base: number
  if (pricingType === "AREA" && defaultArea > 0 && actArea > 0) {
    base = Math.round(baseTierPrice * actArea / defaultArea) * dims.qty
  } else {
    base = Math.round(baseTierPrice) * dims.qty
  }
  // Material + Finish delta (per sqft × area)
  let specDelta = 0
  if (pricingType === "AREA" && actArea > 0) {
    const matDelta = (spec.materialAdj - defaultSpec.materialAdj) * actArea
    const finDelta = (spec.finishAdj   - defaultSpec.finishAdj)   * actArea
    specDelta = Math.round(matDelta + finDelta)
  }
  // Hardware delta (per item × qty)
  const hwDelta = Math.round((spec.hardwareAdj - defaultSpec.hardwareAdj) * dims.qty)
  const addonCost = Math.round(Object.values(addons).reduce((s, a) => s + a.qty * a.unitPrice, 0))
  return base + specDelta + hwDelta + addonCost
}

function addonTierPrice(addon: DbItemAddon, tier: Tier): number {
  if (tier === "essential") return addon.essential_price ?? 0
  if (tier === "standard")  return addon.standard_price  ?? 0
  if (tier === "premium")   return addon.premium_price   ?? 0
  return addon.luxury_price ?? 0
}

function globalAddonTierPrice(addon: DbGlobalAddon, tier: Tier): number {
  if (tier === "essential") return addon.essential_price ?? 0
  if (tier === "standard")  return addon.standard_price  ?? 0
  if (tier === "premium")   return addon.premium_price   ?? 0
  return addon.luxury_price ?? 0
}

function tierPrice(v: DbRoomItemVariant, tier: Tier) {
  if (tier === "essential") return v.essential_price
  if (tier === "standard")  return v.standard_price
  if (tier === "premium")   return v.premium_price
  return v.luxury_price
}

function autoSpec(tier: Tier, wo: WizardOptions): ItemSpec {
  const mat = wo.materials.find(m => m.tier === TIER_MAT_TIER[tier]) ?? wo.materials[0]
  const fin = wo.finishes[TIER_FINISH_IDX[tier]] ?? wo.finishes.find(f => f.is_base) ?? wo.finishes[0]
  const hw  = wo.hardware.find(h => h.tier === TIER_HW_TIER[tier]) ?? wo.hardware[0]
  return {
    material: mat?.material_name ?? "", materialAdj: mat?.price_adjustment_per_sqft ?? 0,
    finish:   fin?.finish_name   ?? "", finishAdj:   fin?.price_adjustment_per_sqft  ?? 0,
    hardware: hw?.hardware_name  ?? "", hardwareAdj: hw?.price_adjustment_per_item   ?? 0,
  }
}

function defaultDims(v: DbRoomItemVariant): VDims {
  return { w: v.default_width_ft ?? 0, h: v.default_height_ft ?? 0, d: 1.5, qty: 1 }
}

const ICONS: Record<string, string> = {
  grid: "▦", table: "▬", mirror: "▭", layers: "≡", partition: "▤",
  bench: "⊟", shelf: "☰", lightbulb: "✦", wardrobe: "▤",
}
const icon = (n: string | null) => (n && ICONS[n]) ? ICONS[n] : "◈"

const tierBadgeCls = (tier: Tier) =>
  tier === "essential" ? "bg-slate-600"
  : tier === "standard" ? "bg-blue-600"
  : tier === "premium"  ? "bg-amber-500"
  : "bg-violet-600"

const emptyElectrical = (): RoomElectricalPlan => ({
  switchBoards: 0, plugPoints5amp: 0, plugPoints15amp: 0,
  lightsCeiling: 0, lightsWall: 0, lightsCove: 0, lightsSpot: 0,
  acPoints: 0, acType: "Split", fanPoints: 0, tvPoints: 0,
  dataPoints: 0, exhaustFan: 0, gyserPoint: 0, washerPoint: 0, notes: "",
})
const emptyConfig = (): RoomBuilderConfig =>
  ({ items: [], electrical: emptyElectrical(), designNotes: "", roomMaterials: {} })

// ─── Restore selections from saved config ─────────────────────────────────────

function restoreSelections(cfg?: RoomBuilderConfig): Record<string, ItemSelection> {
  if (!cfg?.builderSelections) return {}
  const out: Record<string, ItemSelection> = {}
  for (const [itemId, s] of Object.entries(cfg.builderSelections)) {
    out[itemId] = {
      itemId, itemName: s.itemName, variantId: s.variantId, variantName: s.variantName,
      tier: s.tier as Tier, price: s.price, pricingType: s.pricingType,
      width: s.width, height: s.height, depth: s.depth, qty: s.qty, area: s.area,
      spec: {
        material: s.specMaterial, materialAdj: s.specMaterialAdj,
        finish: s.specFinish, finishAdj: s.specFinishAdj,
        hardware: s.specHardware, hardwareAdj: s.specHardwareAdj,
      },
      notes: s.notes,
      baseTierPrice: (s as any).baseTierPrice ?? s.price,
      defaultWidthFt: (s as any).defaultWidthFt ?? 0,
      defaultHeightFt: (s as any).defaultHeightFt ?? 0,
      selectedAddons: (s as any).selectedAddons ?? {},
      defaultSpec: (s as any).defaultSpec ?? {
        material: s.specMaterial, materialAdj: s.specMaterialAdj,
        finish: s.specFinish, finishAdj: s.specFinishAdj,
        hardware: s.specHardware, hardwareAdj: s.specHardwareAdj,
      },
    }
  }
  return out
}

function restoreItemVariants(cfg?: RoomBuilderConfig): Record<string, string> {
  if (!cfg?.builderSelections) return {}
  const out: Record<string, string> = {}
  for (const [itemId, s] of Object.entries(cfg.builderSelections)) {
    out[itemId] = s.variantId
  }
  return out
}

function restoreItemDims(cfg?: RoomBuilderConfig): Record<string, VDims> {
  if (!cfg?.builderSelections) return {}
  const out: Record<string, VDims> = {}
  for (const [itemId, s] of Object.entries(cfg.builderSelections)) {
    out[`${itemId}:${s.variantId}`] = { w: s.width, h: s.height, d: s.depth, qty: s.qty }
  }
  return out
}

function restoreItemNotes(cfg?: RoomBuilderConfig): Record<string, string> {
  if (!cfg?.builderSelections) return {}
  const out: Record<string, string> = {}
  for (const [itemId, s] of Object.entries(cfg.builderSelections)) {
    if (s.notes) out[itemId] = s.notes
  }
  return out
}

// ─── Root component ───────────────────────────────────────────────────────────

interface Props { onClose: () => void; room: WizardSelectedRoom; initialConfig?: RoomBuilderConfig; onSave: (c: RoomBuilderConfig) => void }

export default function RoomBuilderPage({ onClose, room, initialConfig, onSave }: Props) {
  const [config, setConfig]               = useState<RoomBuilderConfig>(() => initialConfig ?? emptyConfig())
  const [view, setView]                   = useState<View>("items")
  const [selectedItemId, setSelectedItemId] = useState<string | null>(null)
  const [selections, setSelections]       = useState<Record<string, ItemSelection>>(() => restoreSelections(initialConfig))
  const [itemDims, setItemDims]           = useState<Record<string, VDims>>(() => restoreItemDims(initialConfig))
  const [itemNotes, setItemNotes]         = useState<Record<string, string>>(() => restoreItemNotes(initialConfig))
  const [isFinalized, setIsFinalized]     = useState(() => !!initialConfig?.builderSelections && Object.keys(initialConfig.builderSelections).length > 0)
  const [roomAddonSelections, setRoomAddonSelections] = useState<RoomAddonMap>(() => initialConfig?.roomAddons ?? {})

  // ── Catalog room resolution ──
  const { data: catalogRooms = [] } = useQuery<{ catalog_ref_id: string; room_name: string }[]>({
    queryKey: ["catalog-rooms"],
    queryFn: async () => (await api.get("/catalog/rooms")).data,
    staleTime: 5 * 60 * 1000,
  })
  const resolvedRef = useMemo(() => {
    if (catalogRooms.some(r => r.catalog_ref_id === room.key)) return room.key
    const def = ROOM_DEFINITIONS.find(r => r.key === (room.typeKey ?? room.key))
    if (def) {
      const m = catalogRooms.find(r => r.room_name.toLowerCase() === def.label.toLowerCase())
      if (m) return m.catalog_ref_id
    }
    return catalogRooms.find(r => r.room_name.toLowerCase() === room.label.toLowerCase())?.catalog_ref_id ?? room.key
  }, [catalogRooms, room])

  const { data: roomItems = [], isLoading: itemsLoading } = useQuery({
    queryKey: ["catalog-room-items", resolvedRef],
    queryFn: () => fetchRoomItems(resolvedRef),
    staleTime: 5 * 60 * 1000,
  })
  const { data: wizardOpts } = useQuery<WizardOptions>({
    queryKey: ["catalog-wizard-options"],
    queryFn: fetchWizardOpts,
    staleTime: 10 * 60 * 1000,
  })
  const { data: globalAddons = [] } = useQuery<DbGlobalAddon[]>({
    queryKey: ["catalog-global-addons"],
    queryFn: fetchGlobalAddons,
    staleTime: 10 * 60 * 1000,
  })

  // Auto-select first item once loaded
  useEffect(() => {
    if (roomItems.length > 0 && !selectedItemId) {
      setSelectedItemId(roomItems[0].id)
    }
  }, [roomItems, selectedItemId])

  const L = parseDim(room.dimensions.length)
  const B = parseDim(room.dimensions.breadth)
  const H = parseDim(room.dimensions.height || "9")
  const floorArea = L && B ? Math.round(L * B) : 0
  const savedCount = Object.keys(selections).length
  const roomAddonsTotal = Object.values(roomAddonSelections).reduce((s, a) => s + a.qty * a.unitPrice, 0)
  const roomTotal  = Object.values(selections).reduce((s, x) => s + x.price, 0) + roomAddonsTotal

  const getDimsKey = (itemId: string, variantId: string) => `${itemId}:${variantId}`

  const updateElectrical = useCallback((p: Partial<RoomElectricalPlan>) =>
    setConfig(c => ({ ...c, electrical: { ...c.electrical, ...p } })), [])

  // Key: "itemId:variantId" supports multiple variants per item
  const selectTier = useCallback((item: DbRoomItem, variant: DbRoomItemVariant, tier: Tier, wo: WizardOptions) => {
    const selKey      = `${item.id}:${variant.id}`
    const dimsKey     = getDimsKey(item.id, variant.id)
    const dims        = itemDims[dimsKey] ?? defaultDims(variant)
    const base        = tierPrice(variant, tier) ?? 0
    const defaultArea = (variant.default_width_ft ?? 0) * (variant.default_height_ft ?? 0)
    // Preserve overridden spec if already selected at same tier; otherwise auto-assign
    const prevSel  = selections[selKey]
    const spec     = (prevSel && prevSel.tier === tier) ? prevSel.spec : autoSpec(tier, wo)
    // defaultSpec is always the auto-spec for the chosen tier (used for delta pricing)
    const defaultSpec = autoSpec(tier, wo)
    // When tier changes, update addon unit prices to match new tier
    const prevAddons = prevSel?.selectedAddons ?? {}
    const updatedAddons: AddonMap = {}
    // (addon unitPrices will be refreshed by ItemConfig in the next render; keep qty)
    for (const [id, a] of Object.entries(prevAddons)) {
      updatedAddons[id] = a  // unitPrice will be corrected by onAddonChange callback
    }
    const area  = dims.w > 0 && dims.h > 0 ? +(dims.w * dims.h).toFixed(2) : 0
    const price = calcTotalPrice(base, variant.pricing_type, defaultArea, dims, spec, defaultSpec, updatedAddons)
    const notes = itemNotes[item.id] ?? ""
    setSelections(p => ({
      ...p,
      [selKey]: {
        itemId: item.id, itemName: item.item_name,
        variantId: variant.id, variantName: variant.variant_name,
        tier, price, pricingType: variant.pricing_type,
        width: dims.w, height: dims.h, depth: dims.d, qty: dims.qty, area,
        spec, notes,
        baseTierPrice: base,
        defaultWidthFt: variant.default_width_ft ?? 0,
        defaultHeightFt: variant.default_height_ft ?? 0,
        selectedAddons: updatedAddons,
        defaultSpec,
      },
    }))
  }, [itemDims, itemNotes, selections])

  const handleSave = () => {
    const builtItems: RoomBuilderItem[] = Object.values(selections).map(sel => ({
      id: sel.variantId,
      category: "WOODWORK" as WorkCategory,
      name: sel.itemName,
      description: `${sel.variantName} · ${sel.tier.toUpperCase()} · ${fmt(sel.price)}`,
      length: sel.depth || 0,
      width: sel.width || 0,
      height: sel.height || 0,
      unit: sel.pricingType === "AREA" ? "sqft" : "nos",
      quantity: sel.qty,
      placement: "none" as PlacementTag,
      material: sel.spec.material,
      finish: sel.spec.finish,
      hardware: sel.spec.hardware,
      notes: sel.notes,
      subItems: [],
    }))

    const builderSelections: Record<string, RoomBuilderSelection> = {}
    for (const sel of Object.values(selections)) {
      const key = `${sel.itemId}:${sel.variantId}`
      builderSelections[key] = {
        itemId: sel.itemId, itemName: sel.itemName,
        variantId: sel.variantId, variantName: sel.variantName,
        tier: sel.tier, price: sel.price, pricingType: sel.pricingType,
        width: sel.width, height: sel.height, depth: sel.depth, qty: sel.qty, area: sel.area,
        specMaterial: sel.spec.material, specMaterialAdj: sel.spec.materialAdj,
        specFinish: sel.spec.finish, specFinishAdj: sel.spec.finishAdj,
        specHardware: sel.spec.hardware, specHardwareAdj: sel.spec.hardwareAdj,
        notes: sel.notes,
        // Extended persistence for recalculation
        ...({
          baseTierPrice: sel.baseTierPrice,
          defaultWidthFt: sel.defaultWidthFt,
          defaultHeightFt: sel.defaultHeightFt,
          selectedAddons: sel.selectedAddons,
          defaultSpec: sel.defaultSpec,
        } as any),
      }
    }

    const finalConfig: RoomBuilderConfig = {
      ...config,
      items: builtItems,
      builderTotal: roomTotal,
      builderSelections,
      roomAddons: Object.keys(roomAddonSelections).length > 0 ? roomAddonSelections : undefined,
    }
    setIsFinalized(true)
    onSave(finalConfig)
    onClose()
  }

  const selectedItem = roomItems.find(i => i.id === selectedItemId)

  // ─────────────────────── RENDER ────────────────────────────────────────────

  return (
    <div className="flex h-full flex-col bg-slate-50">

      {/* ── Top bar ── */}
      <header className="shrink-0 border-b bg-white px-6 py-3 flex items-center justify-between gap-4">
        <div className="flex items-center gap-2 text-sm">
          <button onClick={onClose} className="flex items-center gap-1 text-muted-foreground hover:text-primary">
            <ArrowLeft className="h-4 w-4" />Smart Quotation
          </button>
          <ChevronRight className="h-3.5 w-3.5 text-slate-300" />
          <span className="text-muted-foreground">Room Builder</span>
          <ChevronRight className="h-3.5 w-3.5 text-slate-300" />
          <span className="font-semibold text-slate-800">{room.label}</span>
        </div>

        <div className="flex items-center gap-3">
          <div className="hidden md:flex items-center gap-3 text-xs text-slate-500 border-r pr-3">
            {floorArea > 0 && (
              <>
                <span className="flex items-center gap-1"><Ruler className="h-3 w-3" />{L}×{B}×{H} ft</span>
                <span className="font-semibold text-slate-700">{floorArea} sqft floor</span>
              </>
            )}
          </div>

          <span className="text-xs text-slate-500">
            <span className="font-bold text-green-600">{savedCount}</span> / {roomItems.length} items
          </span>

          {isFinalized && savedCount > 0 && (
            <span className="text-sm font-bold text-amber-600">{fmt(roomTotal)}</span>
          )}

          <Button size="sm" variant="outline" onClick={() => setView("electrical")}>
            <Zap className="mr-1.5 h-3.5 w-3.5 text-blue-500" />Electrical
          </Button>
          {savedCount > 0 && (
            <Button size="sm" variant="outline"
              onClick={() => { setIsFinalized(true); setView("review") }}>
              <CheckCircle2 className="mr-1.5 h-3.5 w-3.5 text-amber-500" />Review
            </Button>
          )}
          <Button size="sm" onClick={handleSave} className="bg-green-600 hover:bg-green-700">
            <Save className="mr-1.5 h-3.5 w-3.5" />Save Room
          </Button>
        </div>
      </header>

      {/* ── Body ── */}
      <div className="flex min-h-0 flex-1 overflow-hidden">

        {view === "electrical" ? (
          <div className="flex-1 overflow-auto p-6">
            <ElectricalView electrical={config.electrical} onUpdate={updateElectrical}
              onBack={() => setView("items")} />
          </div>
        ) : view === "review" ? (
          <div className="flex-1 overflow-auto p-6">
            <ReviewView selections={selections} roomTotal={roomTotal}
              onClear={(key) => setSelections(p => { const n = { ...p }; delete n[key]; return n })}
              onBack={() => setView("items")} onSave={handleSave} />
          </div>
        ) : (
          <>
            {/* ── Left nav menu ── */}
            <nav className="w-56 shrink-0 border-r bg-white overflow-y-auto">
              {/* Room label */}
              <div className="px-4 py-3 border-b bg-slate-50">
                <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Items</p>
                <p className="text-sm font-semibold text-slate-700 mt-0.5">{room.label}</p>
              </div>

              {itemsLoading && (
                <div className="px-4 py-8 text-center text-xs text-muted-foreground">Loading…</div>
              )}
              {!itemsLoading && roomItems.length === 0 && (
                <div className="px-4 py-8 text-center text-xs text-muted-foreground">No items found.</div>
              )}

              {roomItems.map(item => {
                // Collect all selections for this item (multiple variants can be chosen)
                const prefix = item.id + ':'
                const itemSels = Object.values(selections).filter(s => s.itemId === item.id)
                const selCount = itemSels.length
                const isActive = selectedItemId === item.id
                return (
                  <button key={item.id} type="button"
                    onClick={() => setSelectedItemId(item.id)}
                    className={[
                      "w-full flex items-center gap-3 px-4 py-3 text-left border-b border-slate-100 transition-colors",
                      isActive
                        ? "bg-blue-50 border-l-[3px] border-l-blue-500 pl-[13px]"
                        : "hover:bg-slate-50 border-l-[3px] border-l-transparent",
                    ].join(" ")}
                  >
                    <span className={[
                      "flex h-7 w-7 shrink-0 items-center justify-center rounded-md text-sm font-bold",
                      isActive ? "bg-blue-100 text-blue-600" : "bg-slate-100 text-slate-500",
                    ].join(" ")}>
                      {icon(item.icon_name)}
                    </span>
                    <div className="flex-1 min-w-0">
                      <p className={`text-sm truncate ${isActive ? "font-semibold text-blue-700" : "font-medium text-slate-700"}`}>
                        {item.item_name}
                      </p>
                      {selCount > 0 ? (
                        <p className="text-[10px] text-green-600 font-medium">
                          {selCount} variant{selCount > 1 ? 's' : ''} selected
                        </p>
                      ) : (
                        <p className="text-[10px] text-slate-400">{item.variant_count} variants</p>
                      )}
                    </div>
                    {prefix && selCount > 0 && <Check className="h-3.5 w-3.5 text-green-500 shrink-0" />}
                  </button>
                )
              })}
            </nav>

            {/* ── Item config panel ── */}
            <main className="flex-1 overflow-auto p-6">
              {!selectedItem ? (
                <div className="flex h-full items-center justify-center text-muted-foreground text-sm">
                  Select an item from the menu.
                </div>
              ) : (
                <ItemConfig
                  key={selectedItem.id}
                  item={selectedItem}
                  allSelections={selections}
                  itemDims={itemDims}
                  itemNotes={itemNotes}
                  wizardOpts={wizardOpts}
                  onDimsChange={(vId, dims) => {
                    const selKey = getDimsKey(selectedItem.id, vId)
                    setItemDims(p => ({ ...p, [selKey]: dims }))
                    // Re-calc price live if this variant is already selected
                    setSelections(p => {
                      const sel = p[selKey]
                      if (!sel) return p
                      const area = dims.w > 0 && dims.h > 0 ? +(dims.w * dims.h).toFixed(2) : 0
                      const defArea = sel.defaultWidthFt * sel.defaultHeightFt
                      const price = calcTotalPrice(sel.baseTierPrice, sel.pricingType, defArea, dims, sel.spec, sel.defaultSpec ?? sel.spec, sel.selectedAddons ?? {})
                      return { ...p, [selKey]: { ...sel, width: dims.w, height: dims.h, depth: dims.d, qty: dims.qty, area, price } }
                    })
                  }}
                  onNotesChange={(notes) => {
                    setItemNotes(p => ({ ...p, [selectedItem.id]: notes }))
                    // Propagate notes to all selected variants of this item
                    const prefix = selectedItem.id + ':'
                    setSelections(p => {
                      const updated = { ...p }
                      let changed = false
                      for (const key of Object.keys(updated)) {
                        if (key.startsWith(prefix)) {
                          updated[key] = { ...updated[key], notes }
                          changed = true
                        }
                      }
                      return changed ? updated : p
                    })
                  }}
                  onTierSelect={(variant, tier) => {
                    if (wizardOpts) selectTier(selectedItem, variant, tier, wizardOpts)
                  }}
                  onSpecChange={(variantId, spec) => {
                    const selKey = `${selectedItem.id}:${variantId}`
                    setSelections(p => {
                      const sel = p[selKey]
                      if (!sel) return p
                      const newSpec = { ...sel.spec, ...spec } as ItemSpec
                      const dims: VDims = { w: sel.width, h: sel.height, d: sel.depth, qty: sel.qty }
                      const dimsFromState = itemDims[selKey] ?? dims
                      const defArea = sel.defaultWidthFt * sel.defaultHeightFt
                      const price = calcTotalPrice(sel.baseTierPrice, sel.pricingType, defArea, dimsFromState, newSpec, sel.defaultSpec ?? sel.spec, sel.selectedAddons ?? {})
                      return { ...p, [selKey]: { ...sel, spec: newSpec, price } }
                    })
                  }}
                  globalAddons={globalAddons}
                  roomAddonSelections={roomAddonSelections}
                  onRoomAddonChange={(addonId, qty, unitPrice, label, kind) => {
                    setRoomAddonSelections(p => {
                      const n = { ...p }
                      if (qty <= 0) { delete n[addonId] } else { n[addonId] = { qty, unitPrice, label, kind } }
                      return n
                    })
                  }}
                  onAddonChange={(variantId, addonId, qty, unitPrice, addonName) => {
                    const selKey = `${selectedItem.id}:${variantId}`
                    setSelections(p => {
                      const sel = p[selKey]
                      if (!sel) return p
                      const newAddons = { ...sel.selectedAddons }
                      if (qty <= 0) { delete newAddons[addonId] } else { newAddons[addonId] = { qty, unitPrice, name: addonName } }
                      const dims = itemDims[selKey] ?? { w: sel.width, h: sel.height, d: sel.depth, qty: sel.qty }
                      const defArea = sel.defaultWidthFt * sel.defaultHeightFt
                      const price = calcTotalPrice(sel.baseTierPrice, sel.pricingType, defArea, dims, sel.spec, sel.defaultSpec ?? sel.spec, newAddons)
                      return { ...p, [selKey]: { ...sel, selectedAddons: newAddons, price } }
                    })
                  }}
                  onClear={(variantId) => setSelections(p => {
                    const n = { ...p }
                    delete n[`${selectedItem.id}:${variantId}`]
                    return n
                  })}
                />
              )}
            </main>

            {/* ── Right summary ── */}
            <aside className="w-64 shrink-0 border-l bg-white overflow-y-auto px-4 py-5 space-y-4">
              <div className="flex items-center gap-2">
                <ClipboardList className="h-4 w-4 text-primary" />
                <h3 className="font-semibold text-slate-800 text-sm">Room Summary</h3>
              </div>

              {/* Room info */}
              <div className="rounded-lg border p-3 space-y-1.5">
                <p className="font-semibold text-slate-800 text-sm">{room.label}</p>
                <p className="text-xs text-muted-foreground">L×B×H: {L||"–"}×{B||"–"}×{H||"–"} ft</p>
                {floorArea > 0 && (
                  <div className="grid grid-cols-2 gap-2 pt-1">
                    <div className="rounded-md bg-slate-50 p-2 text-center">
                      <p className="text-[10px] text-muted-foreground">Floor</p>
                      <p className="text-sm font-bold text-slate-700">{floorArea} sqft</p>
                    </div>
                    <div className="rounded-md bg-slate-50 p-2 text-center">
                      <p className="text-[10px] text-muted-foreground">Wall</p>
                      <p className="text-sm font-bold text-slate-700">
                        {L && B && H ? Math.round(2*(L+B)*H) : "–"} sqft
                      </p>
                    </div>
                  </div>
                )}
              </div>

              {/* Selected items */}
              <div className="rounded-lg border p-3">
                <p className="text-[10px] font-bold uppercase tracking-wider text-muted-foreground mb-2">
                  Selected ({savedCount})
                </p>
                {savedCount === 0 ? (
                  <p className="text-xs text-slate-400 text-center py-2">None yet</p>
                ) : (
                  <div className="space-y-2.5">
                    {Object.values(selections).map(sel => (
                      <div key={`${sel.itemId}:${sel.variantId}`} className="space-y-1">
                        <div className="flex items-start justify-between gap-2">
                          <div className="min-w-0">
                            <p className="text-xs font-medium truncate text-slate-800">{sel.itemName}</p>
                            <p className="text-[10px] text-muted-foreground truncate">{sel.variantName}</p>
                          </div>
                          <p className="text-xs font-bold shrink-0 text-slate-700">{fmt(sel.price)}</p>
                        </div>
                        <div className="flex items-center gap-1.5 flex-wrap">
                          <span className={`inline-block rounded px-1.5 py-0 text-[9px] font-bold text-white ${tierBadgeCls(sel.tier)}`}>
                            {sel.tier.toUpperCase()}
                          </span>
                          {Object.values(sel.selectedAddons ?? {}).length > 0 && (
                            <span className="text-[9px] text-blue-600 font-medium">
                              +{Object.values(sel.selectedAddons ?? {}).length} add-on{Object.values(sel.selectedAddons ?? {}).length > 1 ? "s" : ""}
                            </span>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* Electrical */}
              <div className="rounded-lg border p-3">
                <div className="flex items-center justify-between mb-1.5">
                  <p className="text-[10px] font-bold uppercase tracking-wider text-muted-foreground">Electrical</p>
                  <button onClick={() => setView("electrical")} className="text-[10px] text-blue-500 hover:underline">Edit</button>
                </div>
                {[
                  { label: "Switches & Plugs", val: config.electrical.switchBoards + config.electrical.plugPoints5amp + config.electrical.plugPoints15amp },
                  { label: "Lights",            val: config.electrical.lightsCeiling + config.electrical.lightsWall + config.electrical.lightsCove + config.electrical.lightsSpot },
                ].map(({ label, val }) => (
                  <div key={label} className="flex justify-between text-[11px]">
                    <span className="text-muted-foreground">{label}</span>
                    <span className="font-semibold">{val}</span>
                  </div>
                ))}
              </div>

              {/* Room Add-ons summary */}
              {Object.keys(roomAddonSelections).length > 0 && (
                <div className="rounded-lg border border-purple-200 bg-purple-50 p-3">
                  <div className="flex items-center justify-between mb-1.5">
                    <p className="text-[10px] font-bold uppercase tracking-wider text-purple-700">Add-ons</p>
                    <button onClick={() => setView("addons")} className="text-[10px] text-purple-500 hover:underline">Edit</button>
                  </div>
                  {Object.entries(roomAddonSelections).map(([id, a]) => (
                    <div key={id} className="flex justify-between text-[11px]">
                      <span className="text-muted-foreground truncate mr-2">{a.label} ×{a.qty}</span>
                      <span className="font-semibold text-purple-700">{fmt(a.qty * a.unitPrice)}</span>
                    </div>
                  ))}
                  <div className="mt-1.5 pt-1.5 border-t border-purple-200 flex justify-between text-[11px] font-bold">
                    <span className="text-purple-800">Add-ons Total</span>
                    <span className="text-purple-700">{fmt(roomAddonsTotal)}</span>
                  </div>
                </div>
              )}

              {/* Total / CTA */}
              {isFinalized && savedCount > 0 ? (
                <div className="rounded-lg border border-amber-200 bg-amber-50 p-3">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-semibold text-amber-900">Room Total</span>
                    <span className="text-lg font-bold text-amber-600">{fmt(roomTotal)}</span>
                  </div>
                  <p className="text-[10px] text-amber-600 mt-0.5">{savedCount} item{savedCount !== 1 ? "s" : ""} confirmed</p>
                </div>
              ) : (
                <div className="rounded-lg border border-dashed p-3 text-center space-y-2">
                  <p className="text-[10px] text-slate-400">
                    {savedCount > 0 ? "Click Review to see final pricing" : "Select items to start"}
                  </p>
                  {savedCount > 0 && (
                    <Button size="sm" variant="outline" className="w-full text-xs"
                      onClick={() => { setIsFinalized(true); setView("review") }}>
                      Review &amp; Finalize
                    </Button>
                  )}
                </div>
              )}
            </aside>
          </>
        )}
      </div>
    </div>
  )
}

// ─── Item-to-addon relevance map ─────────────────────────────────────────────

function getRelevantAddonIds(itemName: string): string[] {
  const n = itemName.toLowerCase()
  const ids: string[] = []

  // Cabinet / storage items
  if (/wardrobe|cabinet|rack|shelf|dresser|chest|bar unit|console|tv unit|study|loft|bookshelf|crockery|display|entertainment/.test(n))
    ids.push("extra-drawer", "lock", "extra-shelf", "profile-light", "sensor-light",
             "handleless-profile", "soft-close-upgrade", "glass-shutter", "mirror-shutter",
             "loft", "cnc-jaali-panel")

  // Mirror / vanity
  if (/mirror|vanity|dressing/.test(n))
    ids.push("backlit-mirror", "sensor-light", "profile-light")

  // Bed / side table
  if (/bed|side table|night stand/.test(n))
    ids.push("sensor-light", "extra-drawer", "lock")

  // False ceiling / cove / lighting
  if (/false ceiling|cove light|ceiling|light/.test(n))
    ids.push("strip-light", "basic-light-point", "premium-light-point", "fan-point", "switchboard-point")

  // Wallpaper / painting / paneling
  if (/wallpaper|painting|panel|wall/.test(n))
    ids.push("cnc-jaali-panel", "strip-light")

  // Kitchen
  if (/kitchen|platform|counter/.test(n))
    ids.push("cutlery-tray", "bottle-pullout", "tandem-drawer", "corner-unit", "tall-unit",
             "pantry-unit", "under-sink-unit", "profile-shutter", "quartz-countertop",
             "extra-drawer", "soft-close-upgrade", "lock")

  // Bathroom / utility
  if (/vanity|bathroom|wash|utility|laundry/.test(n))
    ids.push("under-sink-unit", "backlit-mirror", "basic-light-point", "strip-light")

  // Electrical panels / flooring — no cabinet addons, just electrical
  if (/flooring|electrical|glass|curtain|blind|sofa|chair|table(?! (unit|study))/.test(n))
    ids.push("basic-light-point", "strip-light")

  // Fallback — always show a few generic ones
  if (ids.length === 0)
    ids.push("extra-drawer", "lock", "extra-shelf", "strip-light", "basic-light-point")

  return ids.filter((id, i) => ids.indexOf(id) === i)
}

// ─── Item Config Panel ────────────────────────────────────────────────────────

function ItemConfig({
  item, allSelections, itemDims, itemNotes, wizardOpts,
  globalAddons, roomAddonSelections,
  onDimsChange, onNotesChange, onTierSelect, onSpecChange, onAddonChange, onRoomAddonChange, onClear,
}: {
  item: DbRoomItem
  allSelections: Record<string, ItemSelection>
  itemDims: Record<string, VDims>
  itemNotes: Record<string, string>
  wizardOpts?: WizardOptions
  globalAddons: DbGlobalAddon[]
  roomAddonSelections: RoomAddonMap
  onDimsChange: (vId: string, dims: VDims) => void
  onNotesChange: (notes: string) => void
  onTierSelect: (variant: DbRoomItemVariant, tier: Tier) => void
  onSpecChange: (variantId: string, spec: Partial<ItemSpec>) => void
  onAddonChange: (variantId: string, addonId: string, qty: number, unitPrice: number, addonName: string) => void
  onRoomAddonChange: (addonId: string, qty: number, unitPrice: number, label: string, kind: string) => void
  onClear: (variantId: string) => void
}) {
  const { data: variants = [], isLoading } = useQuery({
    queryKey: ["catalog-room-item-variants", item.id],
    queryFn: () => fetchVariants(item.id),
    staleTime: 5 * 60 * 1000,
  })
  const { data: addons = [] } = useQuery({
    queryKey: ["catalog-item-addons", item.id],
    queryFn: () => fetchAddons(item.id),
    staleTime: 10 * 60 * 1000,
  })

  const [expandedVariantId, setExpandedVariantId] = useState<string | null>(null)
  const hasAutoOpenedRef = useRef(false)

  useEffect(() => {
    if (variants.length > 0 && !hasAutoOpenedRef.current) {
      hasAutoOpenedRef.current = true
      setExpandedVariantId(variants[0].id)
    }
  }, [variants])

  // Count how many variants of this item are selected
  const selectedVariantIds = variants
    .filter(v => !!allSelections[`${item.id}:${v.id}`])
    .map(v => v.id)

  const notes = itemNotes[item.id] ?? ""

  const relevantGlobalAddons = useMemo(() => {
    const ids = getRelevantAddonIds(item.item_name)
    return globalAddons.filter(a => ids.includes(a.addon_id))
  }, [globalAddons, item.item_name])

  if (isLoading) {
    return <div className="flex h-64 items-center justify-center text-sm text-muted-foreground">Loading variants…</div>
  }

  return (
    <div className="space-y-4">

      {/* Item header */}
      <div className="flex items-center gap-3">
        <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-blue-100 text-blue-600 text-lg font-bold">
          {icon(item.icon_name)}
        </span>
        <div className="flex-1">
          <h2 className="text-lg font-bold text-slate-900">{item.item_name}</h2>
          {item.description && <p className="text-sm text-muted-foreground">{item.description}</p>}
        </div>
        {selectedVariantIds.length > 0 && (
          <div className="ml-auto flex items-center gap-2">
            <span className="rounded-full bg-green-100 px-3 py-1 text-xs font-bold text-green-700">
              {selectedVariantIds.length} selected
            </span>
            <span className="text-sm font-bold text-slate-700">
              {fmt(selectedVariantIds.reduce((s, vid) => s + (allSelections[`${item.id}:${vid}`]?.price ?? 0), 0))}
            </span>
          </div>
        )}
      </div>

      {variants.length === 0 ? (
        <p className="text-sm text-muted-foreground">No variants available.</p>
      ) : (
        <div className="rounded-xl border border-slate-200 overflow-hidden divide-y divide-slate-100">
          {variants.map(v => {
            const isExpanded = expandedVariantId === v.id
            const variantSel = allSelections[`${item.id}:${v.id}`]
            const isSelected = !!variantSel
            const dimsKey = `${item.id}:${v.id}`
            const dims = itemDims[dimsKey] ?? defaultDims(v)
            const area = dims.w > 0 && dims.h > 0 ? +(dims.w * dims.h).toFixed(1) : 0
            const tierForVariant = variantSel?.tier

            return (
              <div key={v.id} className={isSelected && !isExpanded ? "bg-green-50/30" : "bg-white"}>

                {/* Variant row header */}
                <button
                  type="button"
                  onClick={() => {
                    setExpandedVariantId(isExpanded ? null : v.id)
                  }}
                  className="w-full flex items-center gap-3 px-4 py-3.5 text-left hover:bg-slate-50 transition-colors"
                >
                  <ChevronDown className={`h-4 w-4 text-slate-400 shrink-0 transition-transform duration-200 ${isExpanded ? "rotate-180" : ""}`} />
                  <div className="flex-1 min-w-0">
                    <p className={`text-sm font-semibold ${isExpanded || isSelected ? "text-slate-900" : "text-slate-600"}`}>
                      {v.variant_name}
                    </p>
                    {v.description && (
                      <p className="text-[11px] text-slate-400 truncate">{v.description}</p>
                    )}
                  </div>
                  <span className="text-[10px] text-slate-400 font-medium shrink-0">
                    {v.pricing_type === "AREA" ? "Area-based" : "Fixed"}
                  </span>
                  {isSelected && (
                    <div className="flex items-center gap-1.5 shrink-0">
                      <span className={`rounded px-2 py-0.5 text-[10px] font-bold text-white ${tierBadgeCls(variantSel!.tier)}`}>
                        {variantSel!.tier.toUpperCase()}
                      </span>
                      <span className="text-xs font-bold text-slate-700">{fmt(variantSel!.price)}</span>
                      <button
                        type="button"
                        onClick={e => { e.stopPropagation(); onClear(v.id) }}
                        className="text-slate-300 hover:text-red-500 p-0.5"
                      >
                        <Trash2 className="h-3.5 w-3.5" />
                      </button>
                    </div>
                  )}
                </button>

                {/* Expanded configuration panel */}
                {isExpanded && (
                  <div className="border-t border-slate-100 bg-slate-50/40 px-5 pb-5 space-y-5">

                    {/* SIZE & QUANTITY */}
                    <div>
                      <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400 pt-4 mb-2">Size &amp; Quantity</p>
                      <div className="flex flex-wrap gap-3 items-end">
                        {([
                          { label: "Width (ft)",  key: "w"   as const, step: 0.5 },
                          { label: "Height (ft)", key: "h"   as const, step: 0.5 },
                          { label: "Depth (ft)",  key: "d"   as const, step: 0.5 },
                          { label: "Qty",         key: "qty" as const, step: 1   },
                        ] as { label: string; key: keyof VDims; step: number }[]).map(({ label, key, step }) => (
                          <div key={key} className="flex flex-col gap-1">
                            <p className="text-[10px] font-semibold text-slate-500">{label}</p>
                            <input
                              type="number" min={0} step={step}
                              value={dims[key] || ""}
                              placeholder="0"
                              onChange={e => {
                                const parsed = parseFloat(e.target.value)
                                const val = Number.isFinite(parsed) && parsed >= 0
                                  ? (key === "qty" ? Math.max(1, Math.round(parsed)) : parsed)
                                  : 0
                                onDimsChange(v.id, { ...dims, [key]: val })
                              }}
                              className="w-20 rounded-lg border border-slate-200 bg-white px-2 py-2 text-sm font-bold text-center focus:outline-none focus:ring-2 focus:ring-blue-400"
                            />
                          </div>
                        ))}
                        {area > 0 && (
                          <div className="flex flex-col items-center justify-center rounded-lg bg-blue-50 border border-blue-100 px-3 py-2">
                            <p className="text-[10px] font-semibold text-blue-400">Area</p>
                            <p className="text-sm font-bold text-blue-700">{area} sqft</p>
                          </div>
                        )}
                      </div>
                      {v.pricing_type === "AREA" && area > 0 && v.default_width_ft && v.default_height_ft && (
                        <p className="mt-1.5 text-[10px] text-violet-500">
                          Prices scaled to your {area} sqft (default: {+(v.default_width_ft * v.default_height_ft).toFixed(0)} sqft)
                        </p>
                      )}
                    </div>

                    {/* BUDGET TIER */}
                    <div>
                      <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-2">Budget Tier</p>
                      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                        {TIERS.map(t => {
                          const base = tierPrice(v, t.key)
                          if (base === null) return null
                          const price = calcPrice(base, v, dims)
                          const active = tierForVariant === t.key
                          return (
                            <button key={t.key} type="button"
                              onClick={() => onTierSelect(v, t.key)}
                              className={[
                                "rounded-xl border-2 px-3 py-3 text-center transition-all",
                                active
                                  ? `${t.activeBg} border-transparent shadow-md`
                                  : `bg-white ${t.inactiveBorder} hover:opacity-80`,
                              ].join(" ")}
                            >
                              <p className={`text-[10px] font-bold uppercase tracking-wider mb-1 ${active ? t.activeText : t.inactiveText}`}>
                                {t.label}
                              </p>
                              <p className={`text-sm font-bold ${active ? t.activeText : "text-slate-800"}`}>
                                {fmt(price)}
                              </p>
                              {dims.qty > 1 && (
                                <p className={`text-[10px] mt-0.5 ${active ? "opacity-80 text-white" : "text-slate-400"}`}>
                                  ×{dims.qty} units
                                </p>
                              )}
                            </button>
                          )
                        })}
                      </div>
                    </div>

                    {/* MATERIAL, FINISH & HARDWARE — shown after tier is selected (hidden for Decorative Light) */}
                    {tierForVariant && wizardOpts && item.item_name !== "Decorative Light" && (
                      <div>
                        <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-3">Material, Finish &amp; Hardware</p>
                        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">

                          {/* Board Material */}
                          <div className="rounded-lg border border-slate-200 bg-white p-3 space-y-1.5">
                            <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Board Material</p>
                            <Select
                              value={variantSel?.spec.material ?? ""}
                              onValueChange={(val) => {
                                const mat = wizardOpts.materials.find(m => m.material_name === val)
                                if (mat) onSpecChange(v.id, { material: mat.material_name, materialAdj: mat.price_adjustment_per_sqft })
                              }}
                            >
                              <SelectTrigger className="h-8 text-xs">
                                <SelectValue placeholder="Select material" />
                              </SelectTrigger>
                              <SelectContent>
                                {wizardOpts.materials.map(m => (
                                  <SelectItem key={m.id} value={m.material_name}>
                                    <span className={m.tier === TIER_MAT_TIER[tierForVariant] ? "font-semibold" : ""}>
                                      {m.material_name}{m.tier === TIER_MAT_TIER[tierForVariant] ? " ✓" : ""}
                                    </span>
                                  </SelectItem>
                                ))}
                              </SelectContent>
                            </Select>
                            <p className="text-[10px] text-slate-400">{fmtAdj(variantSel?.spec.materialAdj ?? 0, "sqft")}</p>
                          </div>

                          {/* Surface Finish */}
                          <div className="rounded-lg border border-slate-200 bg-white p-3 space-y-1.5">
                            <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Surface Finish</p>
                            <Select
                              value={variantSel?.spec.finish ?? ""}
                              onValueChange={(val) => {
                                const fin = wizardOpts.finishes.find(f => f.finish_name === val)
                                if (fin) onSpecChange(v.id, { finish: fin.finish_name, finishAdj: fin.price_adjustment_per_sqft })
                              }}
                            >
                              <SelectTrigger className="h-8 text-xs">
                                <SelectValue placeholder="Select finish" />
                              </SelectTrigger>
                              <SelectContent>
                                {wizardOpts.finishes.map(f => (
                                  <SelectItem key={f.id} value={f.finish_name}>
                                    {f.finish_name}
                                  </SelectItem>
                                ))}
                              </SelectContent>
                            </Select>
                            <p className="text-[10px] text-slate-400">{fmtAdj(variantSel?.spec.finishAdj ?? 0, "sqft")}</p>
                          </div>

                          {/* Hardware */}
                          <div className="rounded-lg border border-slate-200 bg-white p-3 space-y-1.5">
                            <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Hardware</p>
                            <Select
                              value={variantSel?.spec.hardware ?? ""}
                              onValueChange={(val) => {
                                const hw = wizardOpts.hardware.find(h => h.hardware_name === val)
                                if (hw) onSpecChange(v.id, { hardware: hw.hardware_name, hardwareAdj: hw.price_adjustment_per_item })
                              }}
                            >
                              <SelectTrigger className="h-8 text-xs">
                                <SelectValue placeholder="Select hardware" />
                              </SelectTrigger>
                              <SelectContent>
                                {wizardOpts.hardware.map(h => (
                                  <SelectItem key={h.id} value={h.hardware_name}>
                                    <span className={h.tier === TIER_HW_TIER[tierForVariant] ? "font-semibold" : ""}>
                                      {h.hardware_name}{h.tier === TIER_HW_TIER[tierForVariant] ? " ✓" : ""}
                                    </span>
                                  </SelectItem>
                                ))}
                              </SelectContent>
                            </Select>
                            <p className="text-[10px] text-slate-400">{fmtAdj(variantSel?.spec.hardwareAdj ?? 0, "item")}</p>
                          </div>

                        </div>
                      </div>
                    )}

                    {/* GLOBAL ADD-ONS — relevant to this item, shown after tier is selected */}
                    {tierForVariant && relevantGlobalAddons.length > 0 && (
                      <div>
                        <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-3">Add-Ons</p>
                        <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                          {relevantGlobalAddons.map(addon => {
                            const unitPrice = globalAddonTierPrice(addon, tierForVariant)
                            const sel = roomAddonSelections[addon.addon_id]
                            const qty = sel?.qty ?? 0
                            const step = addon.step ?? 1
                            const defaultUnits = addon.default_units ?? 1
                            return (
                              <div key={addon.addon_id}
                                className={[
                                  "flex items-center gap-3 rounded-lg border px-3 py-2.5 transition-colors",
                                  qty > 0 ? "border-violet-200 bg-violet-50" : "border-slate-200 bg-white",
                                ].join(" ")}>
                                <div className="flex-1 min-w-0">
                                  <p className={`text-sm font-medium ${qty > 0 ? "text-violet-800" : "text-slate-700"}`}>
                                    {addon.label}
                                  </p>
                                  <p className="text-[10px] text-slate-400">
                                    {unitPrice > 0 ? `${fmt(unitPrice)} / ${KIND_LABEL[addon.kind] ?? addon.kind}` : "Included"}
                                  </p>
                                </div>
                                <div className="flex items-center gap-1.5 shrink-0">
                                  {qty > 0 ? (
                                    <>
                                      <button type="button"
                                        onClick={() => {
                                          const next = qty - step
                                          onRoomAddonChange(addon.addon_id, next <= 0 ? 0 : next, unitPrice, addon.label, addon.kind)
                                        }}
                                        className="h-6 w-6 rounded border border-slate-200 bg-white text-sm font-bold hover:bg-slate-100 flex items-center justify-center">−</button>
                                      <span className="w-6 text-center text-xs font-bold text-slate-800">{qty}</span>
                                      <button type="button"
                                        onClick={() => onRoomAddonChange(addon.addon_id, qty + step, unitPrice, addon.label, addon.kind)}
                                        className="h-6 w-6 rounded border border-slate-200 bg-white text-sm font-bold hover:bg-slate-100 flex items-center justify-center">+</button>
                                      <span className="text-xs font-bold text-violet-700 ml-1">{fmt(qty * unitPrice)}</span>
                                    </>
                                  ) : (
                                    <button type="button"
                                      onClick={() => onRoomAddonChange(addon.addon_id, defaultUnits, unitPrice, addon.label, addon.kind)}
                                      className="rounded border border-violet-300 bg-violet-50 px-2.5 py-1 text-xs font-semibold text-violet-700 hover:bg-violet-100">
                                      + Add
                                    </button>
                                  )}
                                </div>
                              </div>
                            )
                          })}
                        </div>
                      </div>
                    )}

                    {/* ITEM-SPECIFIC ADD-ONS — shown after tier is selected */}
                    {tierForVariant && addons.length > 0 && (
                      <div>
                        <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-3">Add-Ons</p>
                        <div className="space-y-2">
                          {addons.map(addon => {
                            const unitPrice = addonTierPrice(addon, tierForVariant)
                            const savedQty  = variantSel?.selectedAddons?.[addon.id]?.qty ?? 0
                            const isChecked = savedQty > 0
                            return (
                              <div key={addon.id}
                                className={[
                                  "flex items-center gap-3 rounded-lg border px-3 py-2.5 transition-colors",
                                  isChecked ? "border-blue-200 bg-blue-50" : "border-slate-200 bg-white",
                                ].join(" ")}>
                                <input
                                  type="checkbox"
                                  checked={isChecked}
                                  onChange={e => {
                                    if (e.target.checked) {
                                      onAddonChange(v.id, addon.id, 1, unitPrice, addon.addon_name)
                                    } else {
                                      onAddonChange(v.id, addon.id, 0, unitPrice, addon.addon_name)
                                    }
                                  }}
                                  className="h-4 w-4 rounded border-slate-300 accent-blue-600 cursor-pointer"
                                />
                                <div className="flex-1 min-w-0">
                                  <p className={`text-sm font-medium ${isChecked ? "text-blue-800" : "text-slate-700"}`}>
                                    {addon.addon_name}
                                  </p>
                                  {addon.description && (
                                    <p className="text-[10px] text-slate-400 truncate">{addon.description}</p>
                                  )}
                                </div>
                                <div className="flex items-center gap-2 shrink-0">
                                  {isChecked && (
                                    <div className="flex items-center gap-1">
                                      <button type="button"
                                        onClick={() => onAddonChange(v.id, addon.id, Math.max(1, savedQty - 1), unitPrice, addon.addon_name)}
                                        className="h-5 w-5 rounded border border-slate-200 bg-white text-center text-xs hover:bg-slate-100">−</button>
                                      <span className="w-5 text-center text-xs font-bold text-slate-800">{savedQty}</span>
                                      <button type="button"
                                        onClick={() => onAddonChange(v.id, addon.id, savedQty + 1, unitPrice, addon.addon_name)}
                                        className="h-5 w-5 rounded border border-slate-200 bg-white text-center text-xs hover:bg-slate-100">+</button>
                                    </div>
                                  )}
                                  <span className="text-xs font-semibold text-slate-600">
                                    {unitPrice > 0 ? `${fmt(unitPrice)} / ${addon.unit}` : "Included"}
                                  </span>
                                  {isChecked && unitPrice > 0 && (
                                    <span className="text-xs font-bold text-blue-700">{fmt(unitPrice * savedQty)}</span>
                                  )}
                                </div>
                              </div>
                            )
                          })}
                        </div>
                      </div>
                    )}

                    {/* Notes */}
                    <div>
                      <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-1.5">Notes (optional)</p>
                      <textarea
                        rows={2}
                        placeholder={`Specific instructions for ${item.item_name}…`}
                        value={notes}
                        onChange={e => onNotesChange(e.target.value)}
                        className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-700 placeholder:text-slate-300 focus:outline-none focus:ring-2 focus:ring-blue-400 resize-none"
                      />
                    </div>

                  </div>
                )}
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}

// ─── Addons View ─────────────────────────────────────────────────────────────

const KIND_LABEL: Record<string, string> = { piece: "each", sqft: "sq.ft", runft: "running ft" }

const ADDON_GROUPS = [
  { label: "Cabinet & Storage", ids: ["loft", "mirror-shutter", "extra-drawer", "lock", "profile-light", "sensor-light", "handleless-profile", "soft-close-upgrade", "extra-shelf", "glass-shutter", "backlit-mirror", "cnc-jaali-panel"] },
  { label: "Electrical & Lighting", ids: ["basic-light-point", "premium-light-point", "strip-light", "fan-point", "switchboard-point"] },
  { label: "Kitchen Accessories", ids: ["cutlery-tray", "bottle-pullout", "tandem-drawer", "corner-unit", "tall-unit", "pantry-unit", "under-sink-unit", "profile-shutter", "quartz-countertop"] },
]

function AddonsView({ addons, selections, activeTier, onBack, onChange }: {
  addons: DbGlobalAddon[]
  selections: RoomAddonMap
  activeTier: Tier
  onBack: () => void
  onChange: (addonId: string, qty: number, unitPrice: number, label: string, kind: string) => void
}) {
  const addonMap = useMemo(() => Object.fromEntries(addons.map(a => [a.addon_id, a])), [addons])
  const totalCost = Object.values(selections).reduce((s, a) => s + a.qty * a.unitPrice, 0)

  return (
    <div className="max-w-3xl space-y-5">
      <div className="flex items-center gap-3">
        <button onClick={onBack} className="flex items-center gap-1 text-sm text-muted-foreground hover:text-primary">
          <ArrowLeft className="h-4 w-4" /> Back
        </button>
        <h2 className="text-lg font-bold text-slate-800">Room Add-ons</h2>
        {totalCost > 0 && (
          <span className="ml-auto text-sm font-bold text-purple-700">
            Selected: {new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(totalCost)}
          </span>
        )}
      </div>
      <p className="text-sm text-muted-foreground -mt-3">
        Add optional extras to this room. Prices shown for <span className="font-semibold capitalize text-slate-700">{activeTier}</span> tier.
      </p>

      {ADDON_GROUPS.map(group => {
        const groupAddons = group.ids.map(id => addonMap[id]).filter(Boolean)
        if (groupAddons.length === 0) return null
        return (
          <div key={group.label} className="rounded-xl border bg-white">
            <div className="border-b px-4 py-2.5">
              <h3 className="text-xs font-bold uppercase tracking-wider text-muted-foreground">{group.label}</h3>
            </div>
            <div className="divide-y">
              {groupAddons.map(addon => {
                const unitPrice = globalAddonTierPrice(addon, activeTier)
                const sel = selections[addon.addon_id]
                const qty = sel?.qty ?? 0
                const step = addon.step ?? 1
                const minUnits = addon.min_units ?? 1
                const defaultUnits = addon.default_units ?? 1
                return (
                  <div key={addon.addon_id} className="flex items-center gap-4 px-4 py-3">
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium text-slate-800">{addon.label}</p>
                      <p className="text-xs text-muted-foreground">
                        {new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(unitPrice)}
                        {" / "}{KIND_LABEL[addon.kind] ?? addon.kind}
                        {addon.hint && <span className="ml-2 text-slate-400">· {addon.hint}</span>}
                      </p>
                    </div>
                    <div className="flex items-center gap-2 shrink-0">
                      {qty > 0 ? (
                        <>
                          <button
                            className="h-7 w-7 rounded-full border flex items-center justify-center text-lg font-bold text-slate-600 hover:bg-slate-100"
                            onClick={() => {
                              const next = qty - step
                              onChange(addon.addon_id, next < minUnits ? 0 : next, unitPrice, addon.label, addon.kind)
                            }}
                          >−</button>
                          <span className="w-8 text-center text-sm font-bold text-slate-800">{qty}</span>
                          <button
                            className="h-7 w-7 rounded-full border flex items-center justify-center text-lg font-bold text-slate-600 hover:bg-slate-100"
                            onClick={() => onChange(addon.addon_id, qty + step, unitPrice, addon.label, addon.kind)}
                          >+</button>
                          <span className="w-20 text-right text-sm font-semibold text-purple-700">
                            {new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(qty * unitPrice)}
                          </span>
                        </>
                      ) : (
                        <button
                          className="rounded-full border border-purple-300 bg-purple-50 px-3 py-1 text-xs font-semibold text-purple-700 hover:bg-purple-100"
                          onClick={() => onChange(addon.addon_id, defaultUnits, unitPrice, addon.label, addon.kind)}
                        >
                          + Add
                        </button>
                      )}
                    </div>
                  </div>
                )
              })}
            </div>
          </div>
        )
      })}

      {addons.length === 0 && (
        <div className="rounded-xl border border-dashed p-10 text-center text-muted-foreground text-sm">
          No add-ons available
        </div>
      )}
    </div>
  )
}

// ─── Electrical View ──────────────────────────────────────────────────────────

function ElectricalView({ electrical, onUpdate, onBack }: {
  electrical: RoomElectricalPlan
  onUpdate: (p: Partial<RoomElectricalPlan>) => void
  onBack: () => void
}) {
  const e = electrical
  return (
    <div className="max-w-3xl space-y-5">
      <div className="flex items-center gap-4">
        <button onClick={onBack} className="flex items-center gap-1 text-sm text-muted-foreground hover:text-slate-700">
          <ArrowLeft className="h-4 w-4" />Back
        </button>
        <h2 className="text-xl font-bold">Electrical Plan</h2>
      </div>
      <div className="rounded-2xl border bg-white p-5 shadow-sm space-y-5">
        <div className="grid gap-3 sm:grid-cols-3">
          {[
            { label: "Switch Boards",   key: "switchBoards"    },
            { label: "5A Plug Points",  key: "plugPoints5amp"  },
            { label: "15A Plug Points", key: "plugPoints15amp" },
            { label: "Ceiling Lights",  key: "lightsCeiling"   },
            { label: "Wall Lights",     key: "lightsWall"      },
            { label: "Cove Lights",     key: "lightsCove"      },
            { label: "Spot Lights",     key: "lightsSpot"      },
            { label: "AC Points",       key: "acPoints"        },
            { label: "Fan Points",      key: "fanPoints"       },
            { label: "TV Points",       key: "tvPoints"        },
            { label: "Data Points",     key: "dataPoints"      },
            { label: "Exhaust Fan",     key: "exhaustFan"      },
          ].map(({ label, key }) => (
            <Counter key={key} label={label} value={(e as any)[key]}
              onChange={(v) => onUpdate({ [key]: v } as any)} />
          ))}
        </div>
        {e.acPoints > 0 && (
          <div className="w-48 space-y-2">
            <Label>AC Type</Label>
            <Select value={e.acType} onValueChange={(v) => onUpdate({ acType: v })}>
              <SelectTrigger><SelectValue /></SelectTrigger>
              <SelectContent>
                <SelectItem value="Split">Split AC</SelectItem>
                <SelectItem value="Window">Window AC</SelectItem>
                <SelectItem value="Cassette">Cassette AC</SelectItem>
              </SelectContent>
            </Select>
          </div>
        )}
        <div className="space-y-2">
          <Label>Notes</Label>
          <Textarea rows={2} placeholder="Switch heights, cove light notes…"
            value={e.notes} onChange={ev => onUpdate({ notes: ev.target.value })} />
        </div>
      </div>
    </div>
  )
}

// ─── Review View ──────────────────────────────────────────────────────────────

function ReviewView({ selections, roomTotal, onClear, onBack, onSave }: {
  selections: Record<string, ItemSelection>
  roomTotal: number
  onClear: (id: string) => void
  onBack: () => void
  onSave: () => void
}) {
  const sels = Object.values(selections)
  return (
    <div className="max-w-3xl space-y-5">
      <div className="flex items-center gap-4">
        <button onClick={onBack} className="flex items-center gap-1 text-sm text-muted-foreground hover:text-slate-700">
          <ArrowLeft className="h-4 w-4" />Back
        </button>
        <h2 className="text-xl font-bold">Review &amp; Finalize</h2>
      </div>
      {sels.length === 0 ? (
        <div className="rounded-2xl border border-dashed py-12 text-center text-muted-foreground">
          No items selected. Go back and configure items.
        </div>
      ) : (
        <>
          <div className="rounded-2xl border bg-white shadow-sm overflow-hidden">
            <div className="border-b bg-slate-50 px-5 py-3">
              <p className="text-xs font-bold uppercase tracking-wider text-muted-foreground">
                Selected Items ({sels.length})
              </p>
            </div>
            <div className="divide-y">
              {sels.map(sel => (
                <div key={`${sel.itemId}:${sel.variantId}`} className="px-5 py-4 flex items-start gap-4">
                  <div className="flex-1 min-w-0 space-y-1">
                    <div className="flex items-center gap-2 flex-wrap">
                      <p className="font-semibold text-slate-800">{sel.itemName}</p>
                      <span className="text-xs text-slate-400">·</span>
                      <p className="text-sm text-slate-600">{sel.variantName}</p>
                      <span className={`rounded px-2 py-0.5 text-[10px] font-bold text-white ${tierBadgeCls(sel.tier)}`}>
                        {sel.tier.toUpperCase()}
                      </span>
                    </div>
                    <div className="flex flex-wrap gap-x-3 gap-y-0.5 text-[11px] text-slate-500">
                      {sel.width > 0 && <span>{sel.width}W × {sel.height}H × {sel.depth}D ft</span>}
                      {sel.area > 0  && <span>Area: {sel.area.toFixed(1)} sqft</span>}
                      <span>Qty: {sel.qty}</span>
                      {sel.spec.material && <span>· {sel.spec.material}</span>}
                      {sel.spec.finish   && <span>· {sel.spec.finish}</span>}
                      {sel.spec.hardware && <span>· {sel.spec.hardware}</span>}
                    </div>
                    {Object.values(sel.selectedAddons ?? {}).length > 0 && (
                      <div className="flex flex-wrap gap-x-3 gap-y-0.5 text-[11px] text-blue-600 mt-0.5">
                        {Object.values(sel.selectedAddons ?? {}).map(a => (
                          <span key={a.name}>+ {a.qty}× {a.name} ({fmt(a.qty * a.unitPrice)})</span>
                        ))}
                      </div>
                    )}
                    {sel.notes && <p className="text-[11px] italic text-slate-400">"{sel.notes}"</p>}
                  </div>
                  <div className="flex items-center gap-3 shrink-0">
                    <p className="text-lg font-bold text-slate-800">{fmt(sel.price)}</p>
                    <button type="button" onClick={() => onClear(`${sel.itemId}:${sel.variantId}`)}
                      className="text-slate-300 hover:text-red-500 transition-colors">
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
            <div className="border-t bg-amber-50/80 flex items-center justify-between px-5 py-4">
              <span className="font-bold text-amber-900 text-base">Room Total</span>
              <span className="text-2xl font-bold text-amber-600">{fmt(roomTotal)}</span>
            </div>
          </div>
          <div className="flex justify-end gap-3">
            <Button variant="outline" onClick={onBack}>← Edit Items</Button>
            <Button onClick={onSave} className="bg-green-600 hover:bg-green-700">
              <Save className="mr-2 h-4 w-4" />Save Room · {fmt(roomTotal)}
            </Button>
          </div>
        </>
      )}
    </div>
  )
}

// ─── Counter ──────────────────────────────────────────────────────────────────

function Counter({ label, value, onChange }: { label: string; value: number; onChange: (v: number) => void }) {
  return (
    <div className="flex items-center justify-between rounded-xl border bg-slate-50/80 px-4 py-3">
      <span className="text-sm font-medium text-slate-700">{label}</span>
      <div className="flex items-center gap-2">
        <button type="button" onClick={() => onChange(Math.max(0, value - 1))}
          className="flex h-6 w-6 items-center justify-center rounded-lg border bg-white font-bold hover:bg-slate-100 text-slate-700">−</button>
        <span className="w-5 text-center text-sm font-bold text-slate-800">{value}</span>
        <button type="button" onClick={() => onChange(value + 1)}
          className="flex h-6 w-6 items-center justify-center rounded-lg border bg-white font-bold hover:bg-slate-100 text-slate-700">+</button>
      </div>
    </div>
  )
}
