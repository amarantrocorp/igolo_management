"use client"

import {
  Sofa,
  UtensilsCrossed,
  ChefHat,
  Wrench,
  BedDouble,
  Star,
  Flame,
  DoorOpen,
  Home,
  BookOpen,
  Monitor,
  Wine,
  Footprints,
  LayoutGrid,
} from "lucide-react"
import { Badge } from "@/components/ui/badge"
import { useQuoteWizardStore } from "@/store/quote-wizard-store"
import type { LucideIcon } from "lucide-react"
import type { RoomBuilderConfig, WizardSelectedRoom } from "@/types/quote-wizard"

const fmt = (n: number) =>
  new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(n)

// ── Icon helpers ──

function inferRoomIcon(label: string): LucideIcon {
  const c = label.toLowerCase()
  if (c.includes("bedroom") || c.includes("bed")) return BedDouble
  if (c.includes("living") || c.includes("lounge")) return Sofa
  if (c.includes("kitchen")) return ChefHat
  if (c.includes("dining")) return UtensilsCrossed
  if (c.includes("pooja") || c.includes("prayer")) return Flame
  if (c.includes("foyer") || c.includes("entry")) return DoorOpen
  if (c.includes("study") || c.includes("office")) return BookOpen
  if (c.includes("tv") || c.includes("media")) return Monitor
  if (c.includes("bar") || c.includes("wine")) return Wine
  if (c.includes("balcony") || c.includes("outdoor")) return Star
  if (c.includes("utility") || c.includes("store")) return Wrench
  if (c.includes("shoe") || c.includes("corridor")) return Footprints
  return Home
}

// ── Room Card ──

function RoomCard({
  room,
  onOpenBuilder,
  builderConfig,
}: {
  room: WizardSelectedRoom
  onOpenBuilder: () => void
  builderConfig?: RoomBuilderConfig
}) {
  const RoomIcon = inferRoomIcon(room.label)
  const itemCount = builderConfig?.builderSelections ? Object.keys(builderConfig.builderSelections).length : 0
  const total = builderConfig?.builderTotal ?? 0

  return (
    <div className="flex items-center gap-3 rounded-xl border bg-background px-4 py-3">
      {/* Icon */}
      <div className="rounded-lg p-2 bg-muted text-muted-foreground shrink-0">
        <RoomIcon className="h-4 w-4" />
      </div>

      {/* Label */}
      <div className="flex-1 min-w-0">
        <span className="text-sm font-semibold">{room.label}</span>
        {room.isCustom && (
          <Badge variant="outline" className="ml-2 text-[10px] px-1.5 py-0 h-4">
            Custom
          </Badge>
        )}
        {itemCount > 0 && (
          <p className="text-[11px] text-muted-foreground mt-0.5">
            {itemCount} item{itemCount !== 1 ? "s" : ""} · {fmt(total)}
          </p>
        )}
      </div>

      {/* Room Builder button */}
      <button
        type="button"
        onClick={onOpenBuilder}
        className={[
          "inline-flex items-center gap-1.5 rounded-md border px-3 py-1.5 text-xs font-medium transition-colors",
          itemCount > 0
            ? "border-green-200 bg-green-50 text-green-700 hover:bg-green-100"
            : "border-blue-200 bg-blue-50 text-blue-700 hover:bg-blue-100",
        ].join(" ")}
      >
        <LayoutGrid className="h-3.5 w-3.5" />
        {itemCount > 0 ? "Edit" : "Configure"}
        {itemCount > 0 && (
          <span className="h-2 w-2 rounded-full bg-green-500" />
        )}
      </button>
    </div>
  )
}

// ── Main Step Component ──

export default function StepItems() {
  const { rooms, roomBuilderData, openRoomBuilder } = useQuoteWizardStore()

  return (
    <div className="space-y-6">
      {/* ── Header ── */}
      <div>
        <h2 className="text-lg font-semibold">Configure Rooms</h2>
        <p className="text-sm text-muted-foreground">
          Open the Room Builder for each room to add items, materials, and finishes.
        </p>
      </div>

      {/* ── Room list ── */}
      <div className="space-y-3">
        {rooms.map((room) => (
          <RoomCard
            key={room.key}
            room={room}
            onOpenBuilder={() => openRoomBuilder(room.key)}
            builderConfig={roomBuilderData[room.key]}
          />
        ))}

        {rooms.length === 0 && (
          <div className="rounded-xl border border-dashed p-8 text-center">
            <p className="text-sm text-muted-foreground">
              No rooms selected. Go back to Step 2 to add rooms first.
            </p>
          </div>
        )}
      </div>
    </div>
  )
}
