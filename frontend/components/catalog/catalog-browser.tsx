"use client"

import { useState } from "react"
import { useQuery } from "@tanstack/react-query"
import {
  Search,
  Loader2,
  Package,
  Layers,
  Hammer,
  Paintbrush,
  Grid3X3,
  Lightbulb,
  Droplets,
  Zap,
  Wind,
  Wrench,
  Sofa,
  BookOpen,
  ChevronLeft,
  ChevronRight,
} from "lucide-react"
import api from "@/lib/api"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"

// ── Category config ──────────────────────────────────────────────────────────

const CATEGORIES: {
  key: string
  label: string
  icon: React.ElementType
  description: string
}[] = [
  { key: "boards",              label: "Boards",              icon: Layers,     description: "Plywood, MDF, HDF, particle boards" },
  { key: "laminates",           label: "Laminates",           icon: Paintbrush, description: "Matte, gloss, acrylic, textured sheets" },
  { key: "veneers",             label: "Veneers",             icon: Layers,     description: "Wood veneer sheets by species" },
  { key: "hardware",            label: "Hardware",            icon: Hammer,     description: "Hinges, handles, drawer channels, locks" },
  { key: "paints",              label: "Paints",              icon: Paintbrush, description: "Interior emulsions, primers, textures" },
  { key: "tiles",               label: "Tiles",               icon: Grid3X3,    description: "Ceramic, vitrified, natural stone tiles" },
  { key: "flooring",            label: "Flooring",            icon: Grid3X3,    description: "Laminate, vinyl, engineered wood flooring" },
  { key: "false_ceiling",       label: "False Ceiling",       icon: Wind,       description: "Gypsum boards, grid systems, POP" },
  { key: "lighting",            label: "Lighting",            icon: Lightbulb,  description: "Spots, panels, cove strips, pendants" },
  { key: "sanitaryware",        label: "Sanitaryware",        icon: Droplets,   description: "WCs, wash basins, faucets, bathtubs" },
  { key: "appliances",          label: "Appliances",          icon: Zap,        description: "Kitchen and laundry appliances" },
  { key: "fabric_furnishing",   label: "Fabric & Furnishing", icon: Sofa,       description: "Curtain fabrics, upholstery, blinds" },
  { key: "electrical",          label: "Electrical",          icon: Zap,        description: "Switches, MCBs, conduits, wiring" },
  { key: "plumbing",            label: "Plumbing",            icon: Droplets,   description: "CPVC, UPVC pipes and fittings" },
  { key: "adhesives",           label: "Adhesives",           icon: Package,    description: "Fevicol, white cement, tile adhesives" },
  { key: "modular_accessories", label: "Modular Accessories", icon: Wrench,     description: "Tandem boxes, pull-outs, corner units" },
  { key: "materials_master",    label: "Materials Master",    icon: BookOpen,   description: "Master reference list across all categories" },
]

const TIERS = ["Budget", "Standard", "Premium", "Luxury"]

const TIER_COLORS: Record<string, string> = {
  Budget:   "bg-slate-100 text-slate-700 border-slate-200",
  Standard: "bg-sky-100 text-sky-700 border-sky-200",
  Premium:  "bg-violet-100 text-violet-700 border-violet-200",
  Luxury:   "bg-amber-100 text-amber-700 border-amber-200",
}

// ── Column config per category ───────────────────────────────────────────────

const COLUMN_DEFS: Record<string, { key: string; label: string }[]> = {
  boards: [
    { key: "brand_name",         label: "Brand" },
    { key: "product_line",       label: "Product Line" },
    { key: "board_type",         label: "Type" },
    { key: "thickness_mm",       label: "Thickness (mm)" },
    { key: "size_ft",            label: "Size" },
    { key: "tier",               label: "Tier" },
    { key: "price_per_sqft_inr", label: "₹/sqft" },
  ],
  laminates: [
    { key: "brand_name",         label: "Brand" },
    { key: "product_line",       label: "Product Line" },
    { key: "finish",             label: "Finish" },
    { key: "color_name",         label: "Colour" },
    { key: "thickness_mm",       label: "Thickness (mm)" },
    { key: "tier",               label: "Tier" },
    { key: "price_per_sqft_inr", label: "₹/sqft" },
  ],
  veneers: [
    { key: "brand_name",         label: "Brand" },
    { key: "species",            label: "Species" },
    { key: "veneer_type",        label: "Type" },
    { key: "grain_pattern",      label: "Grain" },
    { key: "thickness_mm",       label: "Thickness (mm)" },
    { key: "tier",               label: "Tier" },
    { key: "price_per_sqft_inr", label: "₹/sqft" },
  ],
  hardware: [
    { key: "brand_name",         label: "Brand" },
    { key: "category",           label: "Category" },
    { key: "sub_category",       label: "Sub-Category" },
    { key: "product_name",       label: "Product" },
    { key: "size_mm",            label: "Size" },
    { key: "finish",             label: "Finish" },
    { key: "tier",               label: "Tier" },
    { key: "price_per_unit_inr", label: "₹/unit" },
  ],
  paints: [
    { key: "brand_name",         label: "Brand" },
    { key: "product_line",       label: "Product Line" },
    { key: "finish",             label: "Finish" },
    { key: "shade_name",         label: "Shade" },
    { key: "pack_size_ltr",      label: "Pack (L)" },
    { key: "coverage_sqft_per_ltr", label: "Coverage (sqft/L)" },
    { key: "tier",               label: "Tier" },
    { key: "price_per_ltr_inr",  label: "₹/Ltr" },
  ],
  tiles: [
    { key: "brand_name",         label: "Brand" },
    { key: "tile_type",          label: "Type" },
    { key: "size_mm",            label: "Size" },
    { key: "finish",             label: "Finish" },
    { key: "design_name",        label: "Design" },
    { key: "tier",               label: "Tier" },
    { key: "price_per_sqft_inr", label: "₹/sqft" },
  ],
  flooring: [
    { key: "brand_name",         label: "Brand" },
    { key: "category",           label: "Type" },
    { key: "design_name",        label: "Design" },
    { key: "thickness_mm",       label: "Thickness (mm)" },
    { key: "ac_rating",          label: "AC Rating" },
    { key: "tier",               label: "Tier" },
    { key: "price_per_sqft_inr", label: "₹/sqft" },
  ],
  false_ceiling: [
    { key: "brand_name",         label: "Brand" },
    { key: "category",           label: "Type" },
    { key: "product_name",       label: "Product" },
    { key: "thickness_mm",       label: "Thickness (mm)" },
    { key: "fire_rating_min",    label: "Fire Rating (min)" },
    { key: "tier",               label: "Tier" },
    { key: "price_per_sqft_inr", label: "₹/sqft" },
  ],
  lighting: [
    { key: "brand_name",         label: "Brand" },
    { key: "category",           label: "Category" },
    { key: "product_name",       label: "Product" },
    { key: "wattage_w",          label: "Wattage (W)" },
    { key: "cct_name",           label: "CCT" },
    { key: "ip_rating",          label: "IP" },
    { key: "tier",               label: "Tier" },
    { key: "price_per_unit_inr", label: "₹/unit" },
  ],
  sanitaryware: [
    { key: "brand_name",         label: "Brand" },
    { key: "category",           label: "Category" },
    { key: "product_name",       label: "Product" },
    { key: "finish",             label: "Finish" },
    { key: "mounting",           label: "Mounting" },
    { key: "tier",               label: "Tier" },
    { key: "price_per_unit_inr", label: "₹/unit" },
  ],
  appliances: [
    { key: "brand_name",         label: "Brand" },
    { key: "category",           label: "Category" },
    { key: "product_name",       label: "Product" },
    { key: "capacity",           label: "Capacity" },
    { key: "warranty_years",     label: "Warranty (yr)" },
    { key: "tier",               label: "Tier" },
    { key: "price_per_unit_inr", label: "₹/unit" },
  ],
  fabric_furnishing: [
    { key: "brand_name",         label: "Brand" },
    { key: "category",           label: "Category" },
    { key: "product_name",       label: "Product" },
    { key: "material_composition", label: "Material" },
    { key: "color_name",         label: "Colour" },
    { key: "tier",               label: "Tier" },
    { key: "price_per_unit_inr", label: "₹/unit" },
  ],
  electrical: [
    { key: "brand_name",         label: "Brand" },
    { key: "category",           label: "Category" },
    { key: "product_name",       label: "Product" },
    { key: "rating",             label: "Rating" },
    { key: "color",              label: "Colour" },
    { key: "tier",               label: "Tier" },
    { key: "price_per_unit_inr", label: "₹/unit" },
  ],
  plumbing: [
    { key: "brand_name",         label: "Brand" },
    { key: "product_name",       label: "Product" },
    { key: "material",           label: "Material" },
    { key: "diameter_inch",      label: "Dia (in)" },
    { key: "length_m",           label: "Length (m)" },
    { key: "tier",               label: "Tier" },
    { key: "price_per_unit_inr", label: "₹/unit" },
  ],
  adhesives: [
    { key: "brand_name",         label: "Brand" },
    { key: "category",           label: "Category" },
    { key: "product_name",       label: "Product" },
    { key: "pack_size",          label: "Pack Size" },
    { key: "coverage_per_unit",  label: "Coverage" },
    { key: "tier",               label: "Tier" },
    { key: "price_per_unit_inr", label: "₹/unit" },
  ],
  modular_accessories: [
    { key: "brand_name",         label: "Brand" },
    { key: "category",           label: "Category" },
    { key: "product_name",       label: "Product" },
    { key: "cabinet_width_mm",   label: "Cabinet (mm)" },
    { key: "finish",             label: "Finish" },
    { key: "tier",               label: "Tier" },
    { key: "price_per_unit_inr", label: "₹/unit" },
  ],
  materials_master: [
    { key: "category",           label: "Category" },
    { key: "sub_category",       label: "Sub-Category" },
    { key: "representative_name", label: "Representative" },
    { key: "brand_name",         label: "Brand" },
    { key: "unit",               label: "Unit" },
    { key: "tier",               label: "Tier" },
    { key: "selling_price_inr",  label: "Selling ₹" },
    { key: "base_price_inr",     label: "Base ₹" },
  ],
}

const DEFAULT_COLS = [
  { key: "brand_name",         label: "Brand" },
  { key: "product_name",       label: "Product" },
  { key: "tier",               label: "Tier" },
  { key: "price_per_unit_inr", label: "₹/unit" },
]

// ── API ──────────────────────────────────────────────────────────────────────

interface CatalogResponse {
  items: Record<string, unknown>[]
  total: number
  category: string
}

async function fetchCatalogProducts(
  category: string,
  tier: string,
  search: string,
  page: number,
): Promise<CatalogResponse> {
  const params: Record<string, string | number> = { category, skip: (page - 1) * 50, limit: 50 }
  if (tier) params.tier = tier
  if (search.trim()) params.search = search.trim()
  const { data } = await api.get<CatalogResponse>("/catalog/products", { params })
  return data
}

// ── Component ────────────────────────────────────────────────────────────────

export function CatalogBrowser() {
  const [activeCategory, setActiveCategory] = useState("boards")
  const [activeTier, setActiveTier] = useState("")
  const [search, setSearch] = useState("")
  const [debouncedSearch, setDebouncedSearch] = useState("")
  const [page, setPage] = useState(1)

  const handleSearchChange = (val: string) => {
    setSearch(val)
    setPage(1)
    clearTimeout((handleSearchChange as unknown as { _t: ReturnType<typeof setTimeout> })._t)
    const t = setTimeout(() => setDebouncedSearch(val), 350)
    ;(handleSearchChange as unknown as { _t: ReturnType<typeof setTimeout> })._t = t
  }

  const { data, isLoading } = useQuery({
    queryKey: ["catalog-products", activeCategory, activeTier, debouncedSearch, page],
    queryFn: () => fetchCatalogProducts(activeCategory, activeTier, debouncedSearch, page),
    staleTime: 2 * 60 * 1000,
    placeholderData: (prev) => prev,
  })

  const columns = COLUMN_DEFS[activeCategory] ?? DEFAULT_COLS
  const totalPages = data ? Math.ceil(data.total / 50) : 0
  const catMeta = CATEGORIES.find((c) => c.key === activeCategory)

  function handleCategoryChange(key: string) {
    setActiveCategory(key)
    setActiveTier("")
    setSearch("")
    setDebouncedSearch("")
    setPage(1)
  }

  return (
    <div className="flex min-h-[600px] rounded-md border overflow-hidden">
      {/* ── Left category rail ── */}
      <aside className="w-56 shrink-0 border-r bg-muted/30 overflow-y-auto py-4 px-2">
        <p className="mb-3 px-3 text-xs font-bold uppercase tracking-wider text-muted-foreground">
          Categories
        </p>
        <nav className="space-y-0.5">
          {CATEGORIES.map((cat) => {
            const Icon = cat.icon
            const isActive = cat.key === activeCategory
            return (
              <button
                key={cat.key}
                type="button"
                onClick={() => handleCategoryChange(cat.key)}
                className={[
                  "flex w-full items-center gap-2.5 rounded-lg px-3 py-2 text-left text-sm font-medium transition-colors",
                  isActive
                    ? "bg-primary text-primary-foreground"
                    : "text-muted-foreground hover:bg-muted hover:text-foreground",
                ].join(" ")}
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span className="truncate">{cat.label}</span>
              </button>
            )
          })}
        </nav>
      </aside>

      {/* ── Main content ── */}
      <div className="flex min-h-0 flex-1 flex-col overflow-hidden">
        {/* Header */}
        <div className="shrink-0 border-b bg-background px-6 py-4">
          <div className="flex items-start justify-between gap-4 flex-wrap">
            <div>
              <h2 className="text-xl font-bold">{catMeta?.label ?? "Catalog"}</h2>
              <p className="mt-0.5 text-sm text-muted-foreground">{catMeta?.description}</p>
            </div>

            <div className="flex items-center gap-2 flex-wrap">
              <div className="flex items-center gap-1">
                <button
                  type="button"
                  onClick={() => { setActiveTier(""); setPage(1) }}
                  className={[
                    "rounded-full border px-3 py-1 text-xs font-medium transition-colors",
                    activeTier === ""
                      ? "bg-primary text-primary-foreground border-primary"
                      : "border-muted bg-background text-muted-foreground hover:border-foreground",
                  ].join(" ")}
                >
                  All Tiers
                </button>
                {TIERS.map((t) => (
                  <button
                    key={t}
                    type="button"
                    onClick={() => { setActiveTier(t); setPage(1) }}
                    className={[
                      "rounded-full border px-3 py-1 text-xs font-medium transition-colors",
                      activeTier === t
                        ? TIER_COLORS[t] + " border-current"
                        : "border-muted bg-background text-muted-foreground hover:border-foreground",
                    ].join(" ")}
                  >
                    {t}
                  </button>
                ))}
              </div>

              <div className="relative">
                <Search className="absolute left-3 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-muted-foreground" />
                <Input
                  className="h-8 w-52 pl-8 text-sm"
                  placeholder="Search brand or product…"
                  value={search}
                  onChange={(e) => handleSearchChange(e.target.value)}
                />
              </div>
            </div>
          </div>

          {data && (
            <p className="mt-2 text-xs text-muted-foreground">
              {data.total.toLocaleString()} products
              {activeTier && ` · ${activeTier}`}
              {debouncedSearch && ` · matching "${debouncedSearch}"`}
            </p>
          )}
        </div>

        {/* Table */}
        <div className="flex-1 overflow-auto">
          {isLoading ? (
            <div className="flex items-center justify-center py-20 gap-2 text-muted-foreground">
              <Loader2 className="h-5 w-5 animate-spin" />
              <span className="text-sm">Loading catalog…</span>
            </div>
          ) : !data?.items.length ? (
            <div className="flex flex-col items-center justify-center py-20 text-muted-foreground">
              <Package className="h-10 w-10 mb-3 opacity-30" />
              <p className="text-sm">No products found.</p>
              {(activeTier || debouncedSearch) && (
                <button
                  type="button"
                  onClick={() => { setActiveTier(""); setSearch(""); setDebouncedSearch("") }}
                  className="mt-2 text-xs text-primary underline"
                >
                  Clear filters
                </button>
              )}
            </div>
          ) : (
            <table className="w-full text-sm">
              <thead className="sticky top-0 z-10 bg-muted/80 backdrop-blur">
                <tr>
                  <th className="px-4 py-3 text-left text-xs font-bold uppercase tracking-wider text-muted-foreground w-8">
                    #
                  </th>
                  {columns.map((col) => (
                    <th
                      key={col.key}
                      className="px-4 py-3 text-left text-xs font-bold uppercase tracking-wider text-muted-foreground"
                    >
                      {col.label}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {data.items.map((row, idx) => (
                  <tr key={String(row.catalog_ref_id ?? idx)} className="hover:bg-muted/30 transition-colors">
                    <td className="px-4 py-2.5 text-xs text-muted-foreground">
                      {(page - 1) * 50 + idx + 1}
                    </td>
                    {columns.map((col) => {
                      const val = row[col.key]
                      if (col.key === "tier" && typeof val === "string") {
                        return (
                          <td key={col.key} className="px-4 py-2.5">
                            <Badge
                              variant="outline"
                              className={`rounded-full text-xs px-2 py-0 ${TIER_COLORS[val] ?? ""}`}
                            >
                              {val}
                            </Badge>
                          </td>
                        )
                      }
                      if (col.key === "hex_color" && typeof val === "string") {
                        return (
                          <td key={col.key} className="px-4 py-2.5">
                            <span className="flex items-center gap-1.5">
                              <span
                                className="h-4 w-4 rounded-full border border-slate-200 shrink-0"
                                style={{ background: val }}
                              />
                              <span className="text-xs text-muted-foreground">{val}</span>
                            </span>
                          </td>
                        )
                      }
                      const display =
                        val === null || val === undefined || val === ""
                          ? <span className="text-muted-foreground/40">—</span>
                          : typeof val === "number"
                          ? val.toLocaleString("en-IN", { maximumFractionDigits: 2 })
                          : String(val)
                      return (
                        <td key={col.key} className="px-4 py-2.5 text-foreground">
                          {display}
                        </td>
                      )
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {/* Pagination */}
        {totalPages > 1 && (
          <div className="shrink-0 border-t bg-background px-6 py-3 flex items-center justify-between">
            <p className="text-xs text-muted-foreground">
              Page {page} of {totalPages}
            </p>
            <div className="flex items-center gap-2">
              <Button
                variant="outline"
                size="sm"
                disabled={page <= 1}
                onClick={() => setPage((p) => p - 1)}
              >
                <ChevronLeft className="h-4 w-4" />
                Prev
              </Button>
              <Button
                variant="outline"
                size="sm"
                disabled={page >= totalPages}
                onClick={() => setPage((p) => p + 1)}
              >
                Next
                <ChevronRight className="h-4 w-4" />
              </Button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
