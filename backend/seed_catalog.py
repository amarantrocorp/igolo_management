"""
Seed all catalog tables from room_builder_catalog.xlsx.

Usage:
    cd backend
    python seed_catalog.py [--xlsx ../room_builder_catalog.xlsx] [--schema public]

Reads each sheet and upserts rows into the corresponding DB table using the
catalog_ref_id (or equivalent PK column) for conflict resolution.
All tables are schema-aware: pass --schema <tenant_schema> to seed a tenant.
"""

import argparse
import asyncio
import sys
from pathlib import Path

import openpyxl
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

# ── Load settings ──────────────────────────────────────────────────────────────
sys.path.insert(0, str(Path(__file__).parent))
from app.core.config import settings  # noqa: E402


# ── Sheet → table mapping ──────────────────────────────────────────────────────
# Each entry: (sheet_name, table_name, pk_column, column_map)
# column_map: { excel_header: db_column } — identity if omitted for a header

SHEET_MAP = [
    (
        "01_Brands",
        "catalog_brands",
        "catalog_ref_id",
        {
            "brand_id":       "catalog_ref_id",
            "brand_name":     "brand_name",
            "origin_country": "origin_country",
            "tier":           "tier",
            "primary_category":"primary_category",
        },
    ),
    (
        "02_Rooms",
        "catalog_rooms",
        "catalog_ref_id",
        {
            "room_id":    "catalog_ref_id",
            "room_name":  "room_name",
            "category":   "category",
            "min_sqft":   "min_sqft",
            "max_sqft":   "max_sqft",
            "description":"description",
        },
    ),
    (
        "03_Furniture_Elements",
        "catalog_furniture_elements",
        "catalog_ref_id",
        {
            "element_id":   "catalog_ref_id",
            "room_id":      "room_ref_id",
            "room_name":    "room_name",
            "element_name": "element_name",
            "category":     "category",
            "typical_qty":  "typical_qty",
            "is_modular":   "is_modular",
        },
    ),
    (
        "04_Units_Conversion",
        "catalog_units",
        "catalog_ref_id",
        {
            "unit_id":           "catalog_ref_id",
            "unit_name":         "unit_name",
            "unit_symbol":       "unit_symbol",
            "base_unit":         "base_unit",
            "conversion_to_base":"conversion_to_base",
            "dimension_type":    "dimension_type",
            "applies_to":        "applies_to",
        },
    ),
    (
        "05_Materials_Master",
        "catalog_materials_master",
        "catalog_ref_id",
        {
            "master_id":          "catalog_ref_id",
            "category":           "category",
            "sub_category":       "sub_category",
            "representative_name":"representative_name",
            "brand_name":         "brand_name",
            "tier":               "tier",
            "unit":               "unit",
            "base_price_inr":     "base_price_inr",
            "selling_price_inr":  "selling_price_inr",
            "markup_percent":     "markup_percent",
            "sku_reference":      "sku_reference",
            "usage_frequency":    "usage_frequency",
            "typical_application":"typical_application",
            "stock_type":         "stock_type",
            "is_active":          "is_active",
        },
    ),
    (
        "06_Boards_Catalog",
        "catalog_boards",
        "catalog_ref_id",
        {
            "board_id":              "catalog_ref_id",
            "brand_id":              "brand_ref_id",
            "brand_name":            "brand_name",
            "product_line":          "product_line",
            "board_type":            "board_type",
            "grade":                 "grade",
            "thickness_mm":          "thickness_mm",
            "size_ft":               "size_ft",
            "sqft_per_sheet":        "sqft_per_sheet",
            "core_type":             "core_type",
            "application":           "application",
            "price_per_sheet_inr":   "price_per_sheet_inr",
            "price_per_sqft_inr":    "price_per_sqft_inr",
            "tier":                  "tier",
            "is_water_resistant":    "is_water_resistant",
            "is_termite_resistant":  "is_termite_resistant",
        },
    ),
    (
        "07_Laminates_Catalog",
        "catalog_laminates",
        "catalog_ref_id",
        {
            "laminate_id":        "catalog_ref_id",
            "brand_id":           "brand_ref_id",
            "brand_name":         "brand_name",
            "product_line":       "product_line",
            "thickness_mm":       "thickness_mm",
            "finish":             "finish",
            "finish_category":    "finish_category",
            "color_name":         "color_name",
            "color_code":         "color_code",
            "hex_color":          "hex_color",
            "size_ft":            "size_ft",
            "sqft_per_sheet":     "sqft_per_sheet",
            "price_per_sheet_inr":"price_per_sheet_inr",
            "price_per_sqft_inr": "price_per_sqft_inr",
            "tier":               "tier",
            "application":        "application",
        },
    ),
    (
        "08_Veneers_Catalog",
        "catalog_veneers",
        "catalog_ref_id",
        {
            "veneer_id":          "catalog_ref_id",
            "brand_id":           "brand_ref_id",
            "brand_name":         "brand_name",
            "species":            "species",
            "origin":             "origin",
            "veneer_type":        "veneer_type",
            "grain_pattern":      "grain_pattern",
            "thickness_mm":       "thickness_mm",
            "size_ft":            "size_ft",
            "sqft_per_sheet":     "sqft_per_sheet",
            "color_tone":         "color_tone",
            "price_per_sheet_inr":"price_per_sheet_inr",
            "price_per_sqft_inr": "price_per_sqft_inr",
            "tier":               "tier",
            "application":        "application",
        },
    ),
    (
        "09_Hardware_Catalog",
        "catalog_hardware",
        "catalog_ref_id",
        {
            "hardware_id":        "catalog_ref_id",
            "brand_id":           "brand_ref_id",
            "brand_name":         "brand_name",
            "category":           "category",
            "sub_category":       "sub_category",
            "product_name":       "product_name",
            "size_mm":            "size_mm",
            "finish":             "finish",
            "load_capacity_kg":   "load_capacity_kg",
            "opening_angle_deg":  "opening_angle_deg",
            "unit":               "unit",
            "price_per_unit_inr": "price_per_unit_inr",
            "tier":               "tier",
            "application":        "application",
        },
    ),
    (
        "10_Paints_Shades",
        "catalog_paints",
        "catalog_ref_id",
        {
            "paint_id":               "catalog_ref_id",
            "brand_id":               "brand_ref_id",
            "brand_name":             "brand_name",
            "product_line":           "product_line",
            "finish":                 "finish",
            "shade_name":             "shade_name",
            "shade_code":             "shade_code",
            "hex_color":              "hex_color",
            "color_family":           "color_family",
            "application":            "application",
            "pack_size_ltr":          "pack_size_ltr",
            "price_per_pack_inr":     "price_per_pack_inr",
            "price_per_ltr_inr":      "price_per_ltr_inr",
            "coverage_sqft_per_ltr":  "coverage_sqft_per_ltr",
            "voc_level":              "voc_level",
            "washable":               "washable",
            "tier":                   "tier",
        },
    ),
    (
        "11_Tiles_Catalog",
        "catalog_tiles",
        "catalog_ref_id",
        {
            "tile_id":            "catalog_ref_id",
            "brand_id":           "brand_ref_id",
            "brand_name":         "brand_name",
            "product_line":       "product_line",
            "tile_type":          "tile_type",
            "application":        "application",
            "size_mm":            "size_mm",
            "thickness_mm":       "thickness_mm",
            "finish":             "finish",
            "design_family":      "design_family",
            "design_name":        "design_name",
            "color_primary":      "color_primary",
            "sqft_per_box":       "sqft_per_box",
            "pieces_per_box":     "pieces_per_box",
            "price_per_sqft_inr": "price_per_sqft_inr",
            "price_per_box_inr":  "price_per_box_inr",
            "tier":               "tier",
            "pei_rating":         "pei_rating",
            "anti_skid":          "anti_skid",
        },
    ),
    (
        "12_Sanitaryware",
        "catalog_sanitaryware",
        "catalog_ref_id",
        {
            "sanitary_id":        "catalog_ref_id",
            "brand_id":           "brand_ref_id",
            "brand_name":         "brand_name",
            "product_line":       "product_line",
            "category":           "category",
            "sub_category":       "sub_category",
            "product_code":       "product_code",
            "product_name":       "product_name",
            "finish":             "finish",
            "mounting":           "mounting",
            "material":           "material",
            "price_per_unit_inr": "price_per_unit_inr",
            "tier":               "tier",
            "warranty_years":     "warranty_years",
        },
    ),
    (
        "13_Lighting_Catalog",
        "catalog_lighting",
        "catalog_ref_id",
        {
            "light_id":           "catalog_ref_id",
            "brand_id":           "brand_ref_id",
            "brand_name":         "brand_name",
            "product_line":       "product_line",
            "category":           "category",
            "mounting":           "mounting",
            "product_name":       "product_name",
            "wattage_w":          "wattage_w",
            "lumens":             "lumens",
            "cct_k":              "cct_k",
            "cct_name":           "cct_name",
            "beam_angle_deg":     "beam_angle_deg",
            "size_mm":            "size_mm",
            "cri":                "cri",
            "driver":             "driver",
            "dimmable":           "dimmable",
            "ip_rating":          "ip_rating",
            "price_per_unit_inr": "price_per_unit_inr",
            "tier":               "tier",
        },
    ),
    (
        "14_Appliances_Kitchen",
        "catalog_appliances",
        "catalog_ref_id",
        {
            "appliance_id":       "catalog_ref_id",
            "brand_id":           "brand_ref_id",
            "brand_name":         "brand_name",
            "category":           "category",
            "sub_category":       "sub_category",
            "model_code":         "model_code",
            "product_name":       "product_name",
            "size_mm":            "size_mm",
            "capacity":           "capacity",
            "power_w":            "power_w",
            "warranty_years":     "warranty_years",
            "price_per_unit_inr": "price_per_unit_inr",
            "tier":               "tier",
            "mounting":           "mounting",
        },
    ),
    (
        "15_Fabric_Furnishing",
        "catalog_fabric_furnishing",
        "catalog_ref_id",
        {
            "fabric_id":          "catalog_ref_id",
            "brand_name":         "brand_name",
            "category":           "category",
            "sub_category":       "sub_category",
            "product_name":       "product_name",
            "material_composition":"material_composition",
            "pattern":            "pattern",
            "color_name":         "color_name",
            "hex_color":          "hex_color",
            "width_mm":           "width_mm",
            "gsm":                "gsm",
            "unit":               "unit",
            "price_per_unit_inr": "price_per_unit_inr",
            "tier":               "tier",
            "application":        "application",
            "is_washable":        "is_washable",
        },
    ),
    (
        "16_False_Ceiling",
        "catalog_false_ceiling",
        "catalog_ref_id",
        {
            "fc_id":              "catalog_ref_id",
            "brand_name":         "brand_name",
            "category":           "category",
            "sub_category":       "sub_category",
            "product_name":       "product_name",
            "thickness_mm":       "thickness_mm",
            "size_mm":            "size_mm",
            "sqft_per_sheet":     "sqft_per_sheet",
            "unit":               "unit",
            "price_per_unit_inr": "price_per_unit_inr",
            "price_per_sqft_inr": "price_per_sqft_inr",
            "application":        "application",
            "tier":               "tier",
            "fire_rating_min":    "fire_rating_min",
            "material_composition":"material_composition",
        },
    ),
    (
        "17_Flooring_Alternate",
        "catalog_flooring",
        "catalog_ref_id",
        {
            "flooring_id":        "catalog_ref_id",
            "brand_name":         "brand_name",
            "category":           "category",
            "sub_category":       "sub_category",
            "product_name":       "product_name",
            "design_name":        "design_name",
            "plank_size_mm":      "plank_size_mm",
            "thickness_mm":       "thickness_mm",
            "ac_rating":          "ac_rating",
            "sqft_per_box":       "sqft_per_box",
            "price_per_sqft_inr": "price_per_sqft_inr",
            "price_per_box_inr":  "price_per_box_inr",
            "tier":               "tier",
            "application":        "application",
            "installation":       "installation",
        },
    ),
    (
        "18_Modular_Accessories",
        "catalog_modular_accessories",
        "catalog_ref_id",
        {
            "accessory_id":       "catalog_ref_id",
            "brand_id":           "brand_ref_id",
            "brand_name":         "brand_name",
            "category":           "category",
            "sub_category":       "sub_category",
            "product_name":       "product_name",
            "cabinet_width_mm":   "cabinet_width_mm",
            "finish":             "finish",
            "material":           "material",
            "unit":               "unit",
            "price_per_unit_inr": "price_per_unit_inr",
            "tier":               "tier",
            "application":        "application",
        },
    ),
    (
        "19_Plumbing_Pipes",
        "catalog_plumbing",
        "catalog_ref_id",
        {
            "pipe_id":            "catalog_ref_id",
            "brand_name":         "brand_name",
            "category":           "category",
            "sub_category":       "sub_category",
            "material":           "material",
            "application":        "application",
            "diameter_inch":      "diameter_inch",
            "diameter_mm":        "diameter_mm",
            "schedule":           "schedule",
            "length_m":           "length_m",
            "unit":               "unit",
            "price_per_unit_inr": "price_per_unit_inr",
            "price_per_pipe_inr": "price_per_pipe_inr",
            "tier":               "tier",
            "working_pressure_bar":"working_pressure_bar",
            "product_name":       "product_name",
        },
    ),
    (
        "20_Electrical_Items",
        "catalog_electrical",
        "catalog_ref_id",
        {
            "electrical_id":      "catalog_ref_id",
            "brand_id":           "brand_ref_id",
            "brand_name":         "brand_name",
            "category":           "category",
            "sub_category":       "sub_category",
            "product_line":       "product_line",
            "product_name":       "product_name",
            "rating":             "rating",
            "color":              "color",
            "pole_count":         "pole_count",
            "unit":               "unit",
            "price_per_unit_inr": "price_per_unit_inr",
            "tier":               "tier",
            "application":        "application",
        },
    ),
    (
        "21_Adhesives_Consumables",
        "catalog_adhesives",
        "catalog_ref_id",
        {
            "adhesive_id":        "catalog_ref_id",
            "brand_name":         "brand_name",
            "category":           "category",
            "sub_category":       "sub_category",
            "product_name":       "product_name",
            "pack_size":          "pack_size",
            "unit":               "unit",
            "price_per_unit_inr": "price_per_unit_inr",
            "coverage_per_unit":  "coverage_per_unit",
            "application":        "application",
            "tier":               "tier",
            "set_time_min":       "set_time_min",
        },
    ),
    (
        "22_Element_Composition_BoM",
        "catalog_element_bom",
        "catalog_ref_id",
        {
            "bom_id":             "catalog_ref_id",
            "element_id":         "element_ref_id",
            "element_name":       "element_name",
            "material_category":  "material_category",
            "material_sub_type":  "material_sub_type",
            "role":               "role",
            "quantity":           "quantity",
            "unit":               "unit",
            "is_optional":        "is_optional",
            "notes":              "notes",
        },
    ),
    (
        "23_Pricing_Tiers",
        "catalog_pricing_tiers",
        "catalog_ref_id",
        {
            "tier_id":                  "catalog_ref_id",
            "element_id":               "element_ref_id",
            "element_name":             "element_name",
            "tier":                     "tier",
            "board_choice":             "board_choice",
            "laminate_choice":          "laminate_choice",
            "hardware_choice":          "hardware_choice",
            "accessory_choice":         "accessory_choice",
            "estimated_cost_inr":       "estimated_cost_inr",
            "estimated_timeline_days":  "estimated_timeline_days",
            "description":              "description",
        },
    ),
]


def _coerce(value):
    """Convert openpyxl cell values to DB-safe Python types."""
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value
    return str(value).strip() if str(value).strip() != "" else None


async def seed_sheet(
    session: AsyncSession,
    ws,
    table: str,
    pk_col: str,
    col_map: dict,
    schema: str,
) -> int:
    headers = [cell.value for cell in ws[1]]
    qualified = f'"{schema}"."{table}"' if schema != "public" else f'"{table}"'
    upserted = 0

    for row in ws.iter_rows(min_row=2, values_only=True):
        if all(v is None for v in row):
            continue

        row_data = {col_map[h]: _coerce(v) for h, v in zip(headers, row) if h in col_map}

        if not row_data.get(pk_col):
            continue

        db_cols = list(row_data.keys())
        placeholders = ", ".join(f":{c}" for c in db_cols)
        updates = ", ".join(
            f'"{c}" = EXCLUDED."{c}"' for c in db_cols if c != pk_col
        )

        sql = text(f"""
            INSERT INTO {qualified} ("id", "created_at", "updated_at", {', '.join(f'"{c}"' for c in db_cols)})
            VALUES (gen_random_uuid(), now(), now(), {placeholders})
            ON CONFLICT ("{pk_col}") DO UPDATE SET {updates}, "updated_at" = now()
        """)

        await session.execute(sql, row_data)
        upserted += 1

    return upserted


async def run(xlsx_path: str, schema: str):
    wb = openpyxl.load_workbook(xlsx_path)

    # Build engine with the correct schema search path
    engine = create_async_engine(settings.DATABASE_URL_SYNC.replace(
        "postgresql://", "postgresql+asyncpg://"
    ) if not settings.DATABASE_URL.startswith("postgresql+asyncpg") else settings.DATABASE_URL)

    Session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with Session() as session:
        if schema != "public":
            await session.execute(text(f'SET search_path TO "{schema}", public'))

        total = 0
        for sheet_name, table, pk_col, col_map in SHEET_MAP:
            if sheet_name not in wb.sheetnames:
                print(f"  SKIP  {sheet_name} (not found in workbook)")
                continue
            ws = wb[sheet_name]
            count = await seed_sheet(session, ws, table, pk_col, col_map, schema)
            print(f"  OK    {sheet_name:35s} → {table:35s}  {count:>5} rows")
            total += count

        await session.commit()
        print(f"\nDone — {total} rows upserted into schema '{schema}'")

    await engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed catalog tables from Excel")
    parser.add_argument(
        "--xlsx",
        default=str(Path(__file__).parent.parent / "room_builder_catalog.xlsx"),
        help="Path to room_builder_catalog.xlsx",
    )
    parser.add_argument(
        "--schema",
        default="public",
        help="Postgres schema name (tenant slug or 'public')",
    )
    args = parser.parse_args()

    print(f"Seeding from: {args.xlsx}")
    print(f"Target schema: {args.schema}\n")
    asyncio.run(run(args.xlsx, args.schema))
