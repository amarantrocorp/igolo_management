import { create } from "zustand"
import api from "@/lib/api"
import type {
  WizardState,
  WizardActions,
  WizardEntryMode,
  WizardRoomDimensions,
  WizardMaterialSelection,
  WizardSelectedRoom,
  PropertyType,
  FloorPlanAnalysis,
  CatalogPricingMap,
} from "@/types/quote-wizard"
import {
  ROOM_DEFINITIONS,
  PACKAGES,
  PROPERTY_DEFAULT_ROOMS,
} from "@/lib/quote-wizard-constants"
import { calcCostBreakdown } from "@/lib/quote-wizard-calc"

const DEFAULT_MATERIALS: WizardMaterialSelection = {
  wood: "BWP_PLY",
  finish: "LAMINATE",
  hardware: "HETTICH_STD",
  countertop: "GRANITE",
}

const DEFAULT_DIMS: WizardRoomDimensions = {
  length: "0",
  breadth: "0",
  height: "9",
}

function emptyState(): WizardState {
  return {
    currentStep: 0,
    entryMode: null,
    uploadedLayoutUrl: null,
    projectDetails: {
      leadId: "",
      clientName: "",
      clientEmail: "",
      clientPhone: "",
      projectName: "",
      city: "Bangalore",
      propertyType: "",
      flatSizeSqft: "",
      budgetRange: "",
      packageType: "",
    },
    rooms: [],
    materials: {
      applyToAll: true,
      global: { ...DEFAULT_MATERIALS },
      perRoom: {},
    },
    selectedAddons: [],
    discount: { flatPercent: "" },
    costBreakdown: {
      baseCost: 0,
      materialUpgrade: 0,
      hardwareUpgrade: 0,
      addonsCost: 0,
      subtotal: 0,
      discountAmount: 0,
      gst: 0,
      finalAmount: 0,
    },
    roomBuilderData: {},
    activeBuilderRoomKey: null,
    draftQuoteId: null,
    draftSaveStatus: "idle",
    catalogPricing: null,
  }
}

export const useQuoteWizardStore = create<WizardState & WizardActions>(
  (set, get) => ({
    ...emptyState(),

    // ── Navigation ──

    goToStep: (step) => {
      set({ currentStep: step })
      if (step >= 4) get().recalculateCosts()
    },

    nextStep: () => {
      const s = get()
      const next = Math.min(s.currentStep + 1, 7)
      set({ currentStep: next })
      if (next >= 4) get().recalculateCosts()
    },

    prevStep: () => {
      const s = get()
      set({ currentStep: Math.max(s.currentStep - 1, 0) })
    },

    setEntryMode: (mode: WizardEntryMode) =>
      set({ entryMode: mode, currentStep: 1 }),

    setUploadedLayout: (url) => set({ uploadedLayoutUrl: url }),

    // ── Step 1: Project Details ──

    updateProjectDetails: (partial) => {
      set((s) => {
        const updated = { ...s.projectDetails, ...partial }

        // When package changes, update default materials
        if (partial.packageType && partial.packageType !== s.projectDetails.packageType) {
          const pkg = PACKAGES.find((p) => p.key === partial.packageType)
          if (pkg) {
            return {
              projectDetails: updated,
              materials: {
                ...s.materials,
                global: {
                  wood: pkg.defaultWood,
                  finish: pkg.defaultFinish,
                  hardware: pkg.defaultHardware,
                  countertop: pkg.defaultCountertop,
                },
              },
            }
          }
        }

        return { projectDetails: updated }
      })
      get().recalculateCosts()
    },

    // ── Step 2: Rooms ──

    toggleRoom: (key, label) => {
      set((s) => {
        const exists = s.rooms.find((r) => r.key === key)
        if (exists) {
          return { rooms: s.rooms.filter((r) => r.key !== key) }
        }

        const newRoom: WizardSelectedRoom = {
          key,
          label,
          dimensions: { ...DEFAULT_DIMS },
          selectedItemKeys: [],
        }
        return { rooms: [...s.rooms, newRoom] }
      })
      get().recalculateCosts()
    },

    selectStandardRooms: () => {
      set((s) => {
        const propType = s.projectDetails.propertyType as PropertyType
        if (!propType) return s

        const defaultKeys = PROPERTY_DEFAULT_ROOMS[propType] ?? []
        const existingKeys = new Set(s.rooms.map((r) => r.key))

        const newRooms: WizardSelectedRoom[] = [...s.rooms]
        for (const key of defaultKeys) {
          if (existingKeys.has(key)) continue
          const roomDef = ROOM_DEFINITIONS.find((r) => r.key === key)
          if (!roomDef) continue

          newRooms.push({
            key,
            label: roomDef.label,
            dimensions: { ...DEFAULT_DIMS },
            selectedItemKeys: [],
          })
        }
        return { rooms: newRooms }
      })
      get().recalculateCosts()
    },

    resetRooms: () => {
      set({ rooms: [] })
      get().recalculateCosts()
    },

    updateRoomDimensions: (key, dims) => {
      set((s) => ({
        rooms: s.rooms.map((r) =>
          r.key === key ? { ...r, dimensions: { ...r.dimensions, ...dims } } : r
        ),
      }))
      get().recalculateCosts()
    },

    addCustomRoom: (label) => {
      const key = `CUSTOM_${Date.now()}`
      set((s) => ({
        rooms: [
          ...s.rooms,
          {
            key,
            label,
            dimensions: { ...DEFAULT_DIMS },
            selectedItemKeys: [],
            isCustom: true,
          },
        ],
      }))
    },

    remapRoomKey: (oldKey, newKey, newLabel) => {
      set((s) => {
        const rooms = s.rooms.map((r) =>
          r.key === oldKey ? { ...r, key: newKey, label: newLabel ?? r.label } : r
        )
        const roomBuilderData = { ...s.roomBuilderData }
        if (oldKey in roomBuilderData) {
          roomBuilderData[newKey] = roomBuilderData[oldKey]
          delete roomBuilderData[oldKey]
        }
        return {
          rooms,
          roomBuilderData,
          ...(s.activeBuilderRoomKey === oldKey ? { activeBuilderRoomKey: newKey } : {}),
        }
      })
    },

    // ── Step 3: Items ──

    toggleItem: (roomKey, itemKey) => {
      set((s) => ({
        rooms: s.rooms.map((r) => {
          if (r.key !== roomKey) return r
          const has = r.selectedItemKeys.includes(itemKey)
          return {
            ...r,
            selectedItemKeys: has
              ? r.selectedItemKeys.filter((k) => k !== itemKey)
              : [...r.selectedItemKeys, itemKey],
          }
        }),
      }))
      get().recalculateCosts()
    },

    selectRecommendedItems: (roomKey) => {
      set((s) => ({
        rooms: s.rooms.map((r) => {
          if (r.key !== roomKey) return r
          const roomDef = ROOM_DEFINITIONS.find((rd) => rd.key === roomKey)
          if (!roomDef) return r
          const recommended = roomDef.items
            .filter((i) => i.tier === "RECOMMENDED")
            .map((i) => i.key)
          return { ...r, selectedItemKeys: recommended }
        }),
      }))
      get().recalculateCosts()
    },

    // ── Step 4: Materials ──

    setApplyToAll: (value) => {
      set((s) => ({ materials: { ...s.materials, applyToAll: value } }))
      get().recalculateCosts()
    },

    updateGlobalMaterial: (partial) => {
      set((s) => ({
        materials: {
          ...s.materials,
          global: { ...s.materials.global, ...partial },
        },
      }))
      get().recalculateCosts()
    },

    updateRoomMaterial: (roomKey, partial) => {
      set((s) => ({
        materials: {
          ...s.materials,
          perRoom: {
            ...s.materials.perRoom,
            [roomKey]: {
              ...(s.materials.perRoom[roomKey] ?? s.materials.global),
              ...partial,
            },
          },
        },
      }))
      get().recalculateCosts()
    },

    // ── Step 5: Add-ons ──

    toggleAddon: (addonKey) => {
      set((s) => ({
        selectedAddons: s.selectedAddons.includes(addonKey)
          ? s.selectedAddons.filter((k) => k !== addonKey)
          : [...s.selectedAddons, addonKey],
      }))
      get().recalculateCosts()
    },

    // ── Step 6: Discount ──

    setDiscount: (percent) => {
      set({ discount: { flatPercent: percent } })
      get().recalculateCosts()
    },

    // ── Room Builder ──

    updateRoomBuilder: (roomKey, config) => {
      set((s) => ({
        roomBuilderData: { ...s.roomBuilderData, [roomKey]: config },
      }))
    },

    clearRoomBuilder: (roomKey) => {
      set((s) => {
        const next = { ...s.roomBuilderData }
        delete next[roomKey]
        return { roomBuilderData: next }
      })
    },

    openRoomBuilder: (roomKey) => set({ activeBuilderRoomKey: roomKey }),

    closeRoomBuilder: () => set({ activeBuilderRoomKey: null }),

    // ── Cost Recalculation ──

    recalculateCosts: () => {
      const s = get()
      if (s.currentStep < 4) return   // keep costs at zero until Materials step
      const breakdown = calcCostBreakdown(s, s.catalogPricing)
      set({ costBreakdown: breakdown })
    },

    // ── Catalog Pricing ──

    setCatalogPricing: (map: CatalogPricingMap) => {
      set({ catalogPricing: map })
      const s = get()
      if (s.currentStep < 4) return   // don't trigger cost calc before Materials step
      const breakdown = calcCostBreakdown(s, map)
      set({ costBreakdown: breakdown })
    },

    // ── Floor Plan AI ──

    applyFloorPlanAnalysis: (analysis: FloorPlanAnalysis) => {
      // Map bhk_config to PropertyType ("3 BHK" → "3BHK")
      let propertyType: PropertyType | "" = ""
      if (analysis.bhk_config) {
        const cleaned = analysis.bhk_config.replace(/\s+/g, "") as PropertyType
        if (["1BHK", "2BHK", "3BHK", "4BHK"].includes(cleaned)) {
          propertyType = cleaned
        }
      }
      if (!propertyType && analysis.property_type) {
        const pt = analysis.property_type.toUpperCase()
        if (["VILLA", "PENTHOUSE", "OFFICE", "COMMERCIAL"].includes(pt)) {
          propertyType = pt as PropertyType
        }
      }

      // Map suggested_package
      const validPackages = ["BASIC", "STANDARD", "PREMIUM", "LUXURY"]
      const packageType = analysis.suggested_package && validPackages.includes(analysis.suggested_package)
        ? analysis.suggested_package as "BASIC" | "STANDARD" | "PREMIUM" | "LUXURY"
        : ""

      // Update project details
      set((s) => ({
        projectDetails: {
          ...s.projectDetails,
          propertyType,
          flatSizeSqft: analysis.total_carpet_area_sqft ? String(Math.round(analysis.total_carpet_area_sqft)) : s.projectDetails.flatSizeSqft,
          packageType,
        },
      }))

      // Build rooms from analysis — track base-key counts for deduplication
      const newRooms: WizardSelectedRoom[] = []
      const keyCount: Record<string, number> = {}

      for (const detected of analysis.rooms) {
        const roomDef = detected.matched_key
          ? ROOM_DEFINITIONS.find((r) => r.key === detected.matched_key)
          : null

        const baseKey = roomDef
          ? roomDef.key
          : `CUSTOM_${detected.name.toUpperCase().replace(/\s+/g, "_")}`
        const label = roomDef
          ? detected.name || roomDef.label
          : detected.name

        // Deduplicate: second Utility → "UTILITY_2", third → "UTILITY_3", etc.
        keyCount[baseKey] = (keyCount[baseKey] ?? 0) + 1
        const uniqueKey = keyCount[baseKey] > 1 ? `${baseKey}_${keyCount[baseKey]}` : baseKey

        // selectedItemKeys unused — items are configured via Room Builder
        const selectedItemKeys: string[] = []

        newRooms.push({
          key: uniqueKey,
          typeKey: baseKey,        // preserved for catalog & cost lookups
          label,
          dimensions: {
            length: detected.length_ft ? String(detected.length_ft) : "0",
            breadth: detected.breadth_ft ? String(detected.breadth_ft) : "0",
            height: detected.height_ft ? String(detected.height_ft) : "9",
          },
          selectedItemKeys,
          isCustom: !roomDef,
          aiAreaSqft: detected.area_sqft ?? null,
        })
      }

      set({ rooms: newRooms })

      // Recalculate costs
      get().recalculateCosts()
    },

    // ── Draft Persistence ──

    setDraftQuoteId: (id: string) => set({ draftQuoteId: id }),

    saveDraft: async () => {
      const s = get()

      // Need at least a lead or a client name to create a draft
      if (!s.projectDetails.leadId && !s.projectDetails.clientName.trim()) return

      set({ draftSaveStatus: "saving" })
      try {
        // Serialize only the resumable parts of state (skip derived/computed fields)
        const snapshot = {
          entryMode: s.entryMode,
          uploadedLayoutUrl: s.uploadedLayoutUrl,
          projectDetails: s.projectDetails,
          rooms: s.rooms,
          materials: s.materials,
          selectedAddons: s.selectedAddons,
          discount: s.discount,
          roomBuilderData: s.roomBuilderData,
        }

        let leadId: string | undefined = s.projectDetails.leadId || undefined

        // Auto-create a lead if we don't have one yet but have a client name
        if (!leadId && s.projectDetails.clientName.trim()) {
          const leadResp = await api.post("/crm/leads", {
            name: s.projectDetails.clientName.trim(),
            contact_number: s.projectDetails.clientPhone.trim() || "0000000000",
            email: s.projectDetails.clientEmail.trim() || undefined,
            source: "Quotation Wizard",
            location: s.projectDetails.city || undefined,
          })
          leadId = leadResp.data?.id
          if (leadId) {
            set((st) => ({
              projectDetails: { ...st.projectDetails, leadId: leadId! },
            }))
          }
        }

        const payload: Record<string, unknown> = {
          wizard_state: snapshot,
          package_type: s.projectDetails.packageType || undefined,
          property_type: s.projectDetails.propertyType || undefined,
          flat_size_sqft: s.projectDetails.flatSizeSqft
            ? Number(s.projectDetails.flatSizeSqft)
            : undefined,
          city: s.projectDetails.city || undefined,
          budget_range: s.projectDetails.budgetRange || undefined,
          floor_plan_url: s.uploadedLayoutUrl || undefined,
          total_amount: s.costBreakdown.finalAmount,
        }

        if (s.draftQuoteId) {
          payload.quote_id = s.draftQuoteId
        } else if (leadId) {
          payload.lead_id = leadId
        } else {
          set({ draftSaveStatus: "idle" })
          return
        }

        const resp = await api.post("/quotes/draft", payload)
        const savedId: string = resp.data?.quote_id
        if (savedId) set({ draftQuoteId: savedId })
        set({ draftSaveStatus: "saved" })

        // Reset badge back to idle after 2 s
        setTimeout(() => set({ draftSaveStatus: "idle" }), 2000)
      } catch {
        set({ draftSaveStatus: "error" })
        setTimeout(() => set({ draftSaveStatus: "idle" }), 3000)
      }
    },

    // ── Reset ──

    resetWizard: () => set(emptyState()),
  })
)
