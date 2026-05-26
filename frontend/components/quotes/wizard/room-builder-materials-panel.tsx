"use client"

import { useMemo, useState } from "react"
import { Check, ChevronDown, ChevronUp, Loader2, AlertCircle } from "lucide-react"
import { Badge } from "@/components/ui/badge"
import { cn } from "@/lib/utils"
import { useMaterialsOptions } from "@/hooks/use-materials-options"
import type {
  MaterialSlot,
  RoomMaterialOptionItem,
  RoomMaterialSlotChoice,
  RoomMaterialsChoice,
  RoomMaterialsOptions,
} from "@/types/quote-wizard"

// ── Constants ─────────────────────────────────────────────────────────────────

const TIER_ORDER: Array<"BASIC" | "STANDARD" | "PREMIUM" | "LUXURY"> = [
  "BASIC",
  "STANDARD",
  "PREMIUM",
  "LUXURY",
]

const TIER_META: Record<
  "BASIC" | "STANDARD" | "PREMIUM" | "LUXURY",
  { label: string; color: string; bg: string; border: string }
> = {
  BASIC: {
    label: "Basic",
    color: "text-slate-600",
    bg: "bg-slate-50",
    border: "border-slate-200",
  },
  STANDARD: {
    label: "Standard",
    color: "text-blue-700",
    bg: "bg-blue-50",
    border: "border-blue-200",
  },
  PREMIUM: {
    label: "Premium",
    color: "text-violet-700",
    bg: "bg-violet-50",
    border: "border-violet-200",
  },
  LUXURY: {
    label: "Luxury",
    color: "text-amber-700",
    bg: "bg-amber-50",
    border: "border-amber-200",
  },
}

const SLOT_META: Record<
  MaterialSlot,
  { label: string; description: string; emoji: string; alwaysShow?: boolean }
> = {
  boards: {
    label: "Boards",
    description: "Core substrate for all carpentry — plywood, prelam or HDHMR",
    emoji: "🪵",
    alwaysShow: true,
  },
  finishes: {
    label: "Finishes",
    description: "Surface treatment — laminate, acrylic or veneer",
    emoji: "✨",
    alwaysShow: true,
  },
  hardware: {
    label: "Hardware",
    description: "Hinges, channels and drawer systems",
    emoji: "🔩",
    alwaysShow: true,
  },
  countertops: {
    label: "Countertop & Stone",
    description: "Kitchen slab, vanity top or utility stone",
    emoji: "🗿",
  },
  false_ceilings: {
    label: "False Ceiling",
    description: "Gypsum board, PVC or wooden ceiling material",
    emoji: "🏠",
  },
  paints: {
    label: "Wall Paint",
    description: "Interior emulsion, texture or designer finish",
    emoji: "🎨",
    alwaysShow: true,
  },
}

// ── Helpers ───────────────────────────────────────────────────────────────────

function groupBySubCategory(
  items: RoomMaterialOptionItem[]
): Map<string, Map<"BASIC" | "STANDARD" | "PREMIUM" | "LUXURY", RoomMaterialOptionItem>> {
  const out = new Map<
    string,
    Map<"BASIC" | "STANDARD" | "PREMIUM" | "LUXURY", RoomMaterialOptionItem>
  >()
  for (const item of items) {
    if (!out.has(item.sub_category)) {
      out.set(
        item.sub_category,
        new Map()
      )
    }
    out.get(item.sub_category)!.set(item.package_key, item)
  }
  return out
}

function formatINR(amount: number): string {
  if (!amount) return "—"
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(amount)
}

function detectPreset(
  choice: RoomMaterialsChoice,
  options: RoomMaterialsOptions
): "BASIC" | "STANDARD" | "PREMIUM" | "LUXURY" | "custom" | undefined {
  const slots: MaterialSlot[] = ["boards", "finishes", "hardware", "paints"]
  const filled = slots.filter((s) => choice[s] != null)
  if (filled.length === 0) return undefined

  for (const tier of TIER_ORDER) {
    const allMatch = filled.every((slot) => {
      const slotChoice = choice[slot]
      return slotChoice?.package_key === tier
    })
    if (allMatch) return tier
  }
  return "custom"
}

// ── Sub-components ────────────────────────────────────────────────────────────

function TierPresetBar({
  active,
  onSelect,
}: {
  active?: "BASIC" | "STANDARD" | "PREMIUM" | "LUXURY" | "custom"
  onSelect: (tier: "BASIC" | "STANDARD" | "PREMIUM" | "LUXURY") => void
}) {
  return (
    <div className="rounded-2xl border bg-white p-4 shadow-sm">
      <p className="mb-3 text-sm font-semibold text-slate-700">
        Quick Preset — apply one tier across all materials
      </p>
      <div className="flex flex-wrap gap-2">
        {TIER_ORDER.map((tier) => {
          const meta = TIER_META[tier]
          const isActive = active === tier
          return (
            <button
              key={tier}
              type="button"
              onClick={() => onSelect(tier)}
              className={cn(
                "flex items-center gap-2 rounded-full border px-4 py-2 text-sm font-semibold transition-all",
                isActive
                  ? `${meta.bg} ${meta.border} ${meta.color} shadow-sm ring-2 ring-offset-1 ring-current`
                  : "border-slate-200 bg-white text-slate-500 hover:border-slate-300 hover:bg-slate-50"
              )}
            >
              {isActive && <Check className="h-3.5 w-3.5" />}
              {meta.label}
            </button>
          )
        })}
        {active === "custom" && (
          <span className="flex items-center gap-1 rounded-full border border-orange-200 bg-orange-50 px-4 py-2 text-sm font-semibold text-orange-600">
            Custom Mix
          </span>
        )}
      </div>
    </div>
  )
}

function SubCategoryRow({
  subCategory,
  tiers,
  selected,
  onSelect,
}: {
  subCategory: string
  tiers: Map<"BASIC" | "STANDARD" | "PREMIUM" | "LUXURY", RoomMaterialOptionItem>
  selected?: RoomMaterialSlotChoice
  onSelect: (choice: RoomMaterialSlotChoice) => void
}) {
  const isThisSelected = selected?.sub_category === subCategory

  return (
    <div
      className={cn(
        "rounded-2xl border p-4 transition-all",
        isThisSelected ? "border-blue-300 bg-blue-50/40 shadow-sm" : "border-slate-100 bg-white"
      )}
    >
      <div className="mb-3 flex items-center gap-2">
        {isThisSelected && (
          <div className="flex h-5 w-5 items-center justify-center rounded-full bg-blue-600">
            <Check className="h-3 w-3 text-white" />
          </div>
        )}
        <p className={cn("text-sm font-semibold", isThisSelected ? "text-blue-700" : "text-slate-700")}>
          {subCategory}
        </p>
      </div>

      <div className="grid grid-cols-4 gap-2">
        {TIER_ORDER.map((tier) => {
          const item = tiers.get(tier)
          const meta = TIER_META[tier]
          const isSelected = isThisSelected && selected?.package_key === tier

          if (!item) {
            return (
              <div
                key={tier}
                className="flex flex-col items-center justify-center rounded-xl border border-dashed border-slate-200 p-3 opacity-40"
              >
                <span className="text-xs text-slate-400">{meta.label}</span>
                <span className="text-xs text-slate-300">N/A</span>
              </div>
            )
          }

          return (
            <button
              key={tier}
              type="button"
              onClick={() =>
                onSelect({
                  sub_category: item.sub_category,
                  tier: item.tier,
                  package_key: item.package_key,
                  label: item.label,
                  price: item.price,
                  unit: item.unit,
                })
              }
              className={cn(
                "flex flex-col items-start rounded-xl border p-3 text-left transition-all hover:shadow-md",
                isSelected
                  ? `${meta.bg} ${meta.border} ring-2 ring-offset-1 ${meta.color.replace("text-", "ring-")}`
                  : "border-slate-200 bg-white hover:border-slate-300"
              )}
            >
              <div className="mb-1.5 flex w-full items-center justify-between">
                <span
                  className={cn(
                    "rounded-full px-2 py-0.5 text-xs font-bold",
                    isSelected ? `${meta.bg} ${meta.color}` : "bg-slate-100 text-slate-500"
                  )}
                >
                  {meta.label}
                </span>
                {isSelected && <Check className={cn("h-3.5 w-3.5", meta.color)} />}
              </div>
              <p className="line-clamp-2 text-xs font-medium text-slate-700">{item.label}</p>
              <p className={cn("mt-1 text-sm font-bold", isSelected ? meta.color : "text-slate-600")}>
                {formatINR(item.price)}
                <span className="text-xs font-normal text-slate-400">/{item.unit}</span>
              </p>
            </button>
          )
        })}
      </div>
    </div>
  )
}

function MaterialSlotSection({
  slot,
  items,
  selected,
  onSelect,
}: {
  slot: MaterialSlot
  items: RoomMaterialOptionItem[]
  selected?: RoomMaterialSlotChoice
  onSelect: (choice: RoomMaterialSlotChoice) => void
}) {
  const [expanded, setExpanded] = useState(true)
  const meta = SLOT_META[slot]
  const grouped = useMemo(() => groupBySubCategory(items), [items])

  if (items.length === 0) return null

  return (
    <div className="rounded-2xl border bg-white shadow-sm">
      <button
        type="button"
        onClick={() => setExpanded((prev) => !prev)}
        className="flex w-full items-center justify-between px-5 py-4"
      >
        <div className="flex items-center gap-3">
          <span className="text-xl">{meta.emoji}</span>
          <div className="text-left">
            <p className="text-base font-semibold text-slate-800">{meta.label}</p>
            <p className="text-xs text-slate-500">{meta.description}</p>
          </div>
        </div>
        <div className="flex items-center gap-3">
          {selected && (
            <div className="flex items-center gap-1.5 rounded-full border border-blue-200 bg-blue-50 px-3 py-1">
              <Check className="h-3 w-3 text-blue-600" />
              <span className="text-xs font-semibold text-blue-700">
                {selected.sub_category} · {TIER_META[selected.package_key as keyof typeof TIER_META]?.label ?? selected.tier}
              </span>
            </div>
          )}
          {expanded ? (
            <ChevronUp className="h-4 w-4 text-slate-400" />
          ) : (
            <ChevronDown className="h-4 w-4 text-slate-400" />
          )}
        </div>
      </button>

      {expanded && (
        <div className="border-t px-5 pb-5 pt-4 space-y-3">
          {Array.from(grouped.entries()).map(([subCat, tiers]) => (
            <SubCategoryRow
              key={subCat}
              subCategory={subCat}
              tiers={tiers}
              selected={selected}
              onSelect={onSelect}
            />
          ))}
        </div>
      )}
    </div>
  )
}

// ── Main Panel ────────────────────────────────────────────────────────────────

interface RoomMaterialsPanelProps {
  value: RoomMaterialsChoice
  onChange: (choice: RoomMaterialsChoice) => void
}

export function RoomMaterialsPanel({ value, onChange }: RoomMaterialsPanelProps) {
  const { data: options, isLoading, isError } = useMaterialsOptions()

  const activePreset = useMemo(
    () => (options ? detectPreset(value, options) : undefined),
    [value, options]
  )

  const applyPreset = (tier: "BASIC" | "STANDARD" | "PREMIUM" | "LUXURY") => {
    if (!options) return
    const slots: MaterialSlot[] = [
      "boards",
      "finishes",
      "hardware",
      "countertops",
      "false_ceilings",
      "paints",
    ]
    const next: RoomMaterialsChoice = { preset: tier }
    for (const slot of slots) {
      const match = options[slot].find((item) => item.package_key === tier)
      if (match) {
        next[slot] = {
          sub_category: match.sub_category,
          tier: match.tier,
          package_key: match.package_key,
          label: match.label,
          price: match.price,
          unit: match.unit,
        }
      }
    }
    onChange(next)
  }

  const updateSlot = (slot: MaterialSlot, choice: RoomMaterialSlotChoice) => {
    const next = { ...value, [slot]: choice }
    next.preset = options ? detectPreset(next, options) : "custom"
    onChange(next)
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center gap-3 rounded-2xl border bg-white p-12 text-slate-500">
        <Loader2 className="h-5 w-5 animate-spin" />
        <span>Loading material catalog...</span>
      </div>
    )
  }

  if (isError || !options) {
    return (
      <div className="flex items-center gap-3 rounded-2xl border border-red-200 bg-red-50 p-6 text-red-600">
        <AlertCircle className="h-5 w-5" />
        <div>
          <p className="font-semibold">Could not load material catalog</p>
          <p className="text-sm text-red-500">Save the room as-is or retry later.</p>
        </div>
      </div>
    )
  }

  const SLOT_ORDER: MaterialSlot[] = [
    "boards",
    "finishes",
    "hardware",
    "countertops",
    "false_ceilings",
    "paints",
  ]

  return (
    <div className="space-y-5">
      <TierPresetBar active={activePreset} onSelect={applyPreset} />

      {SLOT_ORDER.map((slot) => {
        const items = options[slot]
        if (items.length === 0 && !SLOT_META[slot].alwaysShow) return null
        if (items.length === 0) {
          return (
            <div
              key={slot}
              className="flex items-center gap-3 rounded-2xl border border-dashed border-slate-200 bg-white p-5 text-slate-400"
            >
              <span className="text-xl">{SLOT_META[slot].emoji}</span>
              <div>
                <p className="text-sm font-semibold">{SLOT_META[slot].label}</p>
                <p className="text-xs">No catalog data available</p>
              </div>
            </div>
          )
        }
        return (
          <MaterialSlotSection
            key={slot}
            slot={slot}
            items={items}
            selected={value[slot]}
            onSelect={(choice) => updateSlot(slot, choice)}
          />
        )
      })}

      {/* Summary strip */}
      {Object.values(value).some((v) => v && typeof v === "object") && (
        <div className="rounded-2xl border border-blue-100 bg-blue-50/50 p-4">
          <p className="mb-2 text-xs font-bold uppercase tracking-wider text-blue-600">
            Selected Palette
          </p>
          <div className="flex flex-wrap gap-2">
            {SLOT_ORDER.map((slot) => {
              const choice = value[slot]
              if (!choice) return null
              const tierMeta = TIER_META[choice.package_key as keyof typeof TIER_META]
              return (
                <div
                  key={slot}
                  className="flex items-center gap-1.5 rounded-full border border-blue-200 bg-white px-3 py-1.5 text-xs shadow-sm"
                >
                  <span>{SLOT_META[slot].emoji}</span>
                  <span className="font-semibold text-slate-700">{choice.sub_category}</span>
                  <Badge
                    variant="outline"
                    className={cn("rounded-full px-1.5 py-0 text-xs", tierMeta?.color, tierMeta?.border)}
                  >
                    {tierMeta?.label ?? choice.tier}
                  </Badge>
                </div>
              )
            })}
          </div>
        </div>
      )}
    </div>
  )
}
