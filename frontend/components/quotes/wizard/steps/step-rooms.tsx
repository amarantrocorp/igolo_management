"use client"

import { useState, useEffect, useRef } from "react"
import { useQuery } from "@tanstack/react-query"
import {
  Check,
  Plus,
  Info,
  RotateCcw,
  Sofa,
  UtensilsCrossed,
  ChefHat,
  Wrench,
  BedDouble,
  BedSingle,
  Star,
  Flame,
  DoorOpen,
  Home,
  BookOpen,
  Monitor,
  Wine,
  Footprints,
  Loader2,
} from "lucide-react"
import { Input } from "@/components/ui/input"
import { Button } from "@/components/ui/button"
import { useQuoteWizardStore } from "@/store/quote-wizard-store"
import { ROOM_DEFINITIONS, PROPERTY_DEFAULT_ROOMS } from "@/lib/quote-wizard-constants"
import api from "@/lib/api"
import type { LucideIcon } from "lucide-react"
import type { PropertyType } from "@/types/quote-wizard"

// ── Icon mapping ──

const ICON_MAP: Record<string, LucideIcon> = {
  Sofa,
  UtensilsCrossed,
  ChefHat,
  Wrench,
  BedDouble,
  BedSingle,
  Star,
  Flame,
  DoorOpen,
  Home,
  BookOpen,
  Monitor,
  Wine,
  Footprints,
}

function inferRoomIcon(roomName: string): string {
  const n = roomName.toLowerCase()
  if (n.includes("living") || n.includes("lounge")) return "Sofa"
  if (n.includes("kitchen")) return "ChefHat"
  if (n.includes("dining")) return "UtensilsCrossed"
  if (n.includes("master") || n.includes("main") || n.includes("bedroom")) return "BedDouble"
  if (n.includes("guest") || n.includes("kids") || n.includes("children")) return "BedSingle"
  if (n.includes("pooja") || n.includes("prayer") || n.includes("puja")) return "Flame"
  if (n.includes("foyer") || n.includes("entry") || n.includes("entrance")) return "DoorOpen"
  if (n.includes("study") || n.includes("office") || n.includes("library")) return "BookOpen"
  if (n.includes("tv") || n.includes("media") || n.includes("entertainment")) return "Monitor"
  if (n.includes("bar") || n.includes("wine")) return "Wine"
  if (n.includes("balcony") || n.includes("terrace") || n.includes("outdoor")) return "Star"
  if (n.includes("utility") || n.includes("store") || n.includes("laundry")) return "Wrench"
  if (n.includes("shoe") || n.includes("foyer") || n.includes("corridor")) return "Footprints"
  return "Home"
}

function RoomIcon({
  name,
  className,
}: {
  name: string
  className?: string
}) {
  const Icon = ICON_MAP[name]
  if (!Icon) return <Home className={className} />
  return <Icon className={className} />
}

interface CatalogRoom {
  catalog_ref_id: string
  room_name: string
  category: string | null
  min_sqft: number | null
  max_sqft: number | null
  description: string | null
}

async function fetchCatalogRooms(): Promise<CatalogRoom[]> {
  const { data } = await api.get<CatalogRoom[]>("/catalog/rooms")
  return data
}

export default function StepRooms() {
  const {
    rooms,
    entryMode,
    projectDetails,
    toggleRoom,
    remapRoomKey,
    resetRooms,
    updateRoomDimensions,
    addCustomRoom,
  } = useQuoteWizardStore()

  const isAiMode = entryMode === "upload"

  // Snapshot of AI rooms captured once on mount — never changes, so all cards stay visible
  const aiSnapshotRef = useRef<typeof rooms>([])
  const snapshotTakenRef = useRef(false)
  useEffect(() => {
    if (isAiMode && !snapshotTakenRef.current && rooms.length > 0) {
      aiSnapshotRef.current = rooms.filter((r) => !r.isCustom)
      snapshotTakenRef.current = true
    }
  }, [isAiMode, rooms])

  // Keys of AI rooms the user has toggled off (greyed out, excluded from store)
  const [disabledKeys, setDisabledKeys] = useState<Set<string>>(new Set())

  function handleAiRoomToggle(room: (typeof rooms)[number]) {
    const isDisabled = disabledKeys.has(room.key)
    if (isDisabled) {
      // Re-enable: restore original room back into store
      setDisabledKeys((prev) => {
        const next = new Set(prev)
        next.delete(room.key)
        return next
      })
      useQuoteWizardStore.setState((s) => ({
        rooms: [...s.rooms, room],
      }))
    } else {
      // Disable: grey it out and remove from store (won't affect cost)
      setDisabledKeys((prev) => new Set(prev).add(room.key))
      useQuoteWizardStore.setState((s) => ({
        rooms: s.rooms.filter((r) => r.key !== room.key),
      }))
    }
  }

  const [customRoomName, setCustomRoomName] = useState("")
  const [showCustomInput, setShowCustomInput] = useState(false)

  const { data: catalogRooms = [], isLoading: roomsLoading } = useQuery({
    queryKey: ["catalog-rooms"],
    queryFn: fetchCatalogRooms,
    staleTime: 5 * 60 * 1000,
  })

  // Auto-remap AI-analysed rooms (key="LIVING_ROOM") to catalog ref IDs ("RM001")
  // so step-items and room-builder can fetch DB data correctly.
  const remapDoneRef = useRef(false)
  useEffect(() => {
    if (catalogRooms.length === 0 || remapDoneRef.current) return
    const catalogRefIdSet = new Set(catalogRooms.map((cr) => cr.catalog_ref_id))
    const needsRemap = rooms.filter((r) => !r.isCustom && !catalogRefIdSet.has(r.key))
    if (needsRemap.length === 0) return
    remapDoneRef.current = true
    for (const room of needsRemap) {
      const catalogRoom = catalogRooms.find(
        (cr) => cr.room_name.toLowerCase() === room.label.toLowerCase()
      )
      if (catalogRoom) {
        remapRoomKey(room.key, catalogRoom.catalog_ref_id, catalogRoom.room_name)
      }
    }
  }, [catalogRooms, rooms, remapRoomKey])

  // Use catalog ref IDs so step-items / room-builder fetch correctly
  function handleSelectStandardRooms() {
    const propType = projectDetails.propertyType as PropertyType
    if (!propType) return
    const defaultKeys = PROPERTY_DEFAULT_ROOMS[propType] ?? []
    const existingKeys = new Set(rooms.map((r) => r.key))
    const existingLabels = new Set(rooms.map((r) => r.label.toLowerCase()))
    for (const roomDefKey of defaultKeys) {
      const roomDef = ROOM_DEFINITIONS.find((r) => r.key === roomDefKey)
      if (!roomDef) continue
      const catalogRoom = catalogRooms.find(
        (cr) => cr.room_name.toLowerCase() === roomDef.label.toLowerCase()
      )
      if (!catalogRoom) continue
      if (existingKeys.has(catalogRoom.catalog_ref_id)) continue
      if (existingLabels.has(roomDef.label.toLowerCase())) continue
      toggleRoom(catalogRoom.catalog_ref_id, catalogRoom.room_name)
    }
  }

  const selectedKeys = new Set(rooms.map((r) => r.key))
  const selectedCount = isAiMode
    ? (aiSnapshotRef.current.length - disabledKeys.size) + rooms.filter((r) => r.isCustom).length
    : rooms.length

  function handleAddCustomRoom() {
    const name = customRoomName.trim()
    if (!name) return
    addCustomRoom(name)
    setCustomRoomName("")
    setShowCustomInput(false)
  }

  return (
    <div className="space-y-6">
      {/* ── Header ── */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h2 className="text-lg font-semibold">Select Rooms</h2>
          <p className="text-sm text-muted-foreground">
            {isAiMode
              ? "Rooms detected from your floor plan. Click a room to exclude it."
              : "Choose rooms to include."}{" "}
            <span className="font-medium text-foreground">
              {selectedCount} selected.
            </span>
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={resetRooms}
            className="gap-1.5"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            Reset
          </Button>
          {!isAiMode && (
            <Button
              size="sm"
              onClick={handleSelectStandardRooms}
              disabled={!projectDetails.propertyType}
              className="gap-1.5"
            >
              Select Standard Rooms
            </Button>
          )}
        </div>
      </div>

      {/* ── Room Grid ── */}
      {roomsLoading && !isAiMode ? (
        <div className="flex items-center justify-center py-10 text-muted-foreground gap-2">
          <Loader2 className="h-5 w-5 animate-spin" />
          <span className="text-sm">Loading rooms…</span>
        </div>
      ) : (
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">

        {/* ── AI mode: render snapshot of AI rooms; click toggles active/disabled ── */}
        {isAiMode && aiSnapshotRef.current.map((room) => {
          const isDisabled = disabledKeys.has(room.key)
          // Get live dimensions from store (user may have edited them)
          const liveRoom = rooms.find((r) => r.key === room.key) ?? room
          return (
            <div
              key={room.key}
              role="button"
              tabIndex={0}
              onClick={() => handleAiRoomToggle(room)}
              onKeyDown={(e) => {
                if (e.key === "Enter" || e.key === " ") {
                  e.preventDefault()
                  handleAiRoomToggle(room)
                }
              }}
              className={`relative flex flex-col items-center rounded-xl border-2 p-4 cursor-pointer transition-all select-none ${
                isDisabled
                  ? "border-border bg-background opacity-40"
                  : "border-blue-500 bg-blue-50/50"
              }`}
            >
              {!isDisabled && (
                <div className="absolute top-2.5 right-2.5 flex h-5 w-5 items-center justify-center rounded-full bg-blue-600">
                  <Check className="h-3 w-3 text-white" />
                </div>
              )}
              <div className={`rounded-lg p-2 mb-2 ${isDisabled ? "bg-muted text-muted-foreground" : "bg-blue-100 text-blue-600"}`}>
                <RoomIcon name={inferRoomIcon(room.label)} className="h-5 w-5" />
              </div>
              <span className={`text-sm font-medium text-center ${isDisabled ? "text-muted-foreground" : "text-foreground"}`}>
                {room.label}
              </span>
              {room.aiAreaSqft && (
                <span className={`mt-0.5 text-[11px] font-semibold px-2 py-0.5 rounded-full ${
                  isDisabled
                    ? "bg-muted text-muted-foreground"
                    : "bg-green-100 text-green-700"
                }`}>
                  {room.aiAreaSqft} sqft
                </span>
              )}
              {!isDisabled && (
                <div className="mt-3 w-full space-y-1.5" onClick={(e) => e.stopPropagation()}>
                  <span className="text-[10px] font-semibold uppercase tracking-wider text-orange-600">
                    Enter L x B x H
                  </span>
                  <div className="flex items-center gap-1">
                    <Input
                      type="number"
                      min={0}
                      placeholder="L"
                      className="h-7 text-xs px-1.5 text-center"
                      value={liveRoom.dimensions.length === "0" ? "" : liveRoom.dimensions.length}
                      onChange={(e) => updateRoomDimensions(room.key, { length: e.target.value || "0" })}
                    />
                    <span className="text-muted-foreground text-xs shrink-0">x</span>
                    <Input
                      type="number"
                      min={0}
                      placeholder="B"
                      className="h-7 text-xs px-1.5 text-center"
                      value={liveRoom.dimensions.breadth === "0" ? "" : liveRoom.dimensions.breadth}
                      onChange={(e) => updateRoomDimensions(room.key, { breadth: e.target.value || "0" })}
                    />
                    <span className="text-muted-foreground text-xs shrink-0">x</span>
                    <Input
                      type="number"
                      min={0}
                      placeholder="H"
                      className="h-7 text-xs px-1.5 text-center"
                      value={liveRoom.dimensions.height === "0" ? "" : liveRoom.dimensions.height}
                      onChange={(e) => updateRoomDimensions(room.key, { height: e.target.value || "0" })}
                    />
                  </div>
                  <p className="text-[10px] text-muted-foreground text-center">in feet</p>
                </div>
              )}
            </div>
          )
        })}

        {/* ── Manual mode: full catalog grid ── */}
        {!isAiMode && catalogRooms.map((roomDef) => {
          const key = roomDef.catalog_ref_id
          const label = roomDef.room_name
          const isSelected = selectedKeys.has(key)
          const selectedRoom = rooms.find((r) => r.key === key)

          return (
            <div
              key={key}
              role="button"
              tabIndex={0}
              onClick={() => toggleRoom(key, label)}
              onKeyDown={(e) => {
                if (e.key === "Enter" || e.key === " ") {
                  e.preventDefault()
                  toggleRoom(key, label)
                }
              }}
              className={`
                relative flex flex-col items-center rounded-xl border-2 p-4 cursor-pointer transition-all
                ${
                  isSelected
                    ? "border-blue-500 bg-blue-50/50"
                    : "border-border bg-background hover:border-muted-foreground/30"
                }
              `}
            >
              {isSelected && (
                <div className="absolute top-2.5 right-2.5 flex h-5 w-5 items-center justify-center rounded-full bg-blue-600">
                  <Check className="h-3 w-3 text-white" />
                </div>
              )}
              <div
                className={`
                  rounded-lg p-2 mb-2
                  ${isSelected ? "bg-blue-100 text-blue-600" : "bg-muted text-muted-foreground"}
                `}
              >
                <RoomIcon name={inferRoomIcon(label)} className="h-5 w-5" />
              </div>
              <span
                className={`text-sm font-medium text-center ${
                  isSelected ? "text-foreground" : "text-muted-foreground"
                }`}
              >
                {label}
              </span>
              {isSelected && selectedRoom && (
                <div className="mt-3 w-full space-y-1.5" onClick={(e) => e.stopPropagation()}>
                  <span className="text-[10px] font-semibold uppercase tracking-wider text-orange-600">
                    Enter L x B x H
                  </span>
                  <div className="flex items-center gap-1">
                    <Input
                      type="number"
                      min={0}
                      placeholder="L"
                      className="h-7 text-xs px-1.5 text-center"
                      value={selectedRoom.dimensions.length === "0" ? "" : selectedRoom.dimensions.length}
                      onChange={(e) => updateRoomDimensions(key, { length: e.target.value || "0" })}
                    />
                    <span className="text-muted-foreground text-xs shrink-0">x</span>
                    <Input
                      type="number"
                      min={0}
                      placeholder="B"
                      className="h-7 text-xs px-1.5 text-center"
                      value={selectedRoom.dimensions.breadth === "0" ? "" : selectedRoom.dimensions.breadth}
                      onChange={(e) => updateRoomDimensions(key, { breadth: e.target.value || "0" })}
                    />
                    <span className="text-muted-foreground text-xs shrink-0">x</span>
                    <Input
                      type="number"
                      min={0}
                      placeholder="H"
                      className="h-7 text-xs px-1.5 text-center"
                      value={selectedRoom.dimensions.height === "0" ? "" : selectedRoom.dimensions.height}
                      onChange={(e) => updateRoomDimensions(key, { height: e.target.value || "0" })}
                    />
                  </div>
                  <p className="text-[10px] text-muted-foreground text-center">in feet</p>
                </div>
              )}
            </div>
          )
        })}

        {/* Custom room cards */}
        {rooms
          .filter((r) => r.isCustom)
          .map((room) => (
            <div
              key={room.key}
              className="relative flex flex-col items-center rounded-xl border-2 border-blue-500 bg-blue-50/50 p-4 transition-all"
            >
              <div className="absolute top-2.5 right-2.5 flex h-5 w-5 items-center justify-center rounded-full bg-blue-600">
                <Check className="h-3 w-3 text-white" />
              </div>
              <div className="rounded-lg p-2 mb-2 bg-blue-100 text-blue-600">
                <Home className="h-5 w-5" />
              </div>
              <span className="text-sm font-medium text-center text-foreground">
                {room.label}
              </span>

              {/* Dimensions */}
              <div className="mt-3 w-full space-y-1.5">
                <span className="text-[10px] font-semibold uppercase tracking-wider text-orange-600">
                  Enter L x B x H
                </span>
                <div className="flex items-center gap-1">
                  <Input
                    type="number"
                    min={0}
                    placeholder="L"
                    className="h-7 text-xs px-1.5 text-center"
                    value={room.dimensions.length === "0" ? "" : room.dimensions.length}
                    onChange={(e) =>
                      updateRoomDimensions(room.key, {
                        length: e.target.value || "0",
                      })
                    }
                  />
                  <span className="text-muted-foreground text-xs shrink-0">x</span>
                  <Input
                    type="number"
                    min={0}
                    placeholder="B"
                    className="h-7 text-xs px-1.5 text-center"
                    value={room.dimensions.breadth === "0" ? "" : room.dimensions.breadth}
                    onChange={(e) =>
                      updateRoomDimensions(room.key, {
                        breadth: e.target.value || "0",
                      })
                    }
                  />
                  <span className="text-muted-foreground text-xs shrink-0">x</span>
                  <Input
                    type="number"
                    min={0}
                    placeholder="H"
                    className="h-7 text-xs px-1.5 text-center"
                    value={room.dimensions.height === "0" ? "" : room.dimensions.height}
                    onChange={(e) =>
                      updateRoomDimensions(room.key, {
                        height: e.target.value || "0",
                      })
                    }
                  />
                </div>
                <p className="text-[10px] text-muted-foreground text-center">
                  in feet
                </p>
              </div>
            </div>
          ))}

        {/* ── Add Custom Room Card ── */}
        <div
          role="button"
          tabIndex={0}
          onClick={() => {
            if (!showCustomInput) setShowCustomInput(true)
          }}
          onKeyDown={(e) => {
            if (e.key === "Enter" || e.key === " ") {
              e.preventDefault()
              if (!showCustomInput) setShowCustomInput(true)
            }
          }}
          className="flex flex-col items-center justify-center rounded-xl border-2 border-dashed border-muted-foreground/30 p-4 cursor-pointer transition-all hover:border-blue-400 hover:bg-blue-50/30 min-h-[120px]"
        >
          {showCustomInput ? (
            <div
              className="w-full space-y-2"
              onClick={(e) => e.stopPropagation()}
            >
              <Input
                autoFocus
                placeholder="Room name"
                className="h-8 text-sm"
                value={customRoomName}
                onChange={(e) => setCustomRoomName(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter") handleAddCustomRoom()
                  if (e.key === "Escape") {
                    setShowCustomInput(false)
                    setCustomRoomName("")
                  }
                }}
              />
              <div className="flex gap-1.5">
                <Button
                  size="sm"
                  className="flex-1 h-7 text-xs"
                  onClick={handleAddCustomRoom}
                  disabled={!customRoomName.trim()}
                >
                  Add
                </Button>
                <Button
                  size="sm"
                  variant="outline"
                  className="h-7 text-xs"
                  onClick={() => {
                    setShowCustomInput(false)
                    setCustomRoomName("")
                  }}
                >
                  Cancel
                </Button>
              </div>
            </div>
          ) : (
            <>
              <div className="rounded-lg p-2 mb-2 bg-muted text-muted-foreground">
                <Plus className="h-5 w-5" />
              </div>
              <span className="text-sm font-medium text-muted-foreground">
                Add Room
              </span>
              <span className="text-[10px] text-muted-foreground text-center mt-0.5">
                Missing a room? Add it here
              </span>
            </>
          )}
        </div>
      </div>
      )}

      {/* ── Info Banner ── */}
      <div className="flex items-start gap-3 rounded-lg bg-blue-50 border border-blue-200 p-4">
        <Info className="h-5 w-5 text-blue-600 shrink-0 mt-0.5" />
        <p className="text-sm text-blue-800">
          Room dimensions (L x B x H) are used to auto-calculate quantities for
          items like false ceilings, wardrobes, and wall panels. Enter
          approximate values in feet for best results.
        </p>
      </div>
    </div>
  )
}
