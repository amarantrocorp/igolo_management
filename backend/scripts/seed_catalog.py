"""
Seed script — loads room_builder_catalog.xlsx into all catalog_* tables.
Run from the backend directory:
  python scripts/seed_catalog.py
"""
import asyncio
import os
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

# Allow importing app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from app.core.config import settings
from app.models.catalog import (
    CatalogBrand, CatalogRoom, CatalogFurnitureElement, CatalogUnit,
    CatalogMaterialMaster, CatalogBoard, CatalogLaminate, CatalogVeneer,
    CatalogHardware, CatalogPaint, CatalogTile, CatalogSanitaryware,
    CatalogLighting, CatalogAppliance, CatalogFabricFurnishing,
    CatalogFalseCeiling, CatalogFlooring, CatalogModularAccessory,
    CatalogPlumbing, CatalogElectrical, CatalogAdhesive,
    CatalogElementBoM, CatalogPricingTier,
)

XLSX_PATH = Path(__file__).parent.parent.parent / "room_builder_catalog.xlsx"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


# ── xlsx helpers ──────────────────────────────────────────────────────────────

def _cell_value(cell: ET.Element) -> str | None:
    t = cell.get("t", "")
    if t == "inlineStr":
        is_el = cell.find(f"{NS}is")
        t_el = is_el.find(f"{NS}t") if is_el is not None else None
        return t_el.text if t_el is not None else None
    v = cell.find(f"{NS}v")
    return v.text if v is not None else None


def _parse_sheet(zf: zipfile.ZipFile, sheet_num: int) -> list[dict[str, Any]]:
    with zf.open(f"xl/worksheets/sheet{sheet_num}.xml") as f:
        root = ET.parse(f).getroot()

    rows = root.findall(f".//{NS}row")
    if not rows:
        return []

    headers: list[str] = []
    data: list[dict[str, Any]] = []

    for row in rows:
        cells = row.findall(f"{NS}c")
        values = [_cell_value(c) for c in cells]
        if not headers:
            headers = [v or "" for v in values]
            continue
        if not any(values):
            continue
        # pad short rows
        while len(values) < len(headers):
            values.append(None)
        data.append(dict(zip(headers, values)))

    return data


# ── type coercions ─────────────────────────────────────────────────────────────

def _str(v) -> str | None:
    return str(v).strip() if v not in (None, "", "None") else None

def _float(v) -> float | None:
    try:
        return float(v) if v not in (None, "", "None") else None
    except (ValueError, TypeError):
        return None

def _int(v) -> int | None:
    try:
        return int(float(v)) if v not in (None, "", "None") else None
    except (ValueError, TypeError):
        return None

def _bool(v) -> bool:
    return str(v).strip() in ("1", "True", "true", "Yes", "yes")


# ── row mappers ───────────────────────────────────────────────────────────────

def map_brand(r): return CatalogBrand(
    catalog_ref_id=r["brand_id"], brand_name=r["brand_name"],
    origin_country=_str(r.get("origin_country")), tier=_str(r.get("tier")),
    primary_category=_str(r.get("primary_category")),
)

def map_room(r): return CatalogRoom(
    catalog_ref_id=r["room_id"], room_name=r["room_name"],
    category=_str(r.get("category")), min_sqft=_float(r.get("min_sqft")),
    max_sqft=_float(r.get("max_sqft")), description=_str(r.get("description")),
)

def map_element(r): return CatalogFurnitureElement(
    catalog_ref_id=r["element_id"], room_ref_id=_str(r.get("room_id")),
    room_name=_str(r.get("room_name")), element_name=r["element_name"],
    category=_str(r.get("category")), typical_qty=_int(r.get("typical_qty")),
    is_modular=_bool(r.get("is_modular")),
)

def map_unit(r): return CatalogUnit(
    catalog_ref_id=r["unit_id"], unit_name=r["unit_name"],
    unit_symbol=_str(r.get("unit_symbol")), base_unit=_str(r.get("base_unit")),
    conversion_to_base=_float(r.get("conversion_to_base")),
    dimension_type=_str(r.get("dimension_type")), applies_to=_str(r.get("applies_to")),
)

def map_material(r): return CatalogMaterialMaster(
    catalog_ref_id=r["master_id"], category=_str(r.get("category")),
    sub_category=_str(r.get("sub_category")), representative_name=r["representative_name"],
    brand_name=_str(r.get("brand_name")), tier=_str(r.get("tier")),
    unit=_str(r.get("unit")), base_price_inr=_float(r.get("base_price_inr")),
    selling_price_inr=_float(r.get("selling_price_inr")),
    markup_percent=_float(r.get("markup_percent")),
    sku_reference=_str(r.get("sku_reference")),
    usage_frequency=_str(r.get("usage_frequency")),
    typical_application=_str(r.get("typical_application")),
    stock_type=_str(r.get("stock_type")), is_active=_bool(r.get("is_active", "1")),
)

def map_board(r): return CatalogBoard(
    catalog_ref_id=r["board_id"], brand_ref_id=_str(r.get("brand_id")),
    brand_name=_str(r.get("brand_name")), product_line=_str(r.get("product_line")),
    board_type=_str(r.get("board_type")), grade=_str(r.get("grade")),
    thickness_mm=_float(r.get("thickness_mm")), size_ft=_str(r.get("size_ft")),
    sqft_per_sheet=_float(r.get("sqft_per_sheet")), core_type=_str(r.get("core_type")),
    application=_str(r.get("application")),
    price_per_sheet_inr=_float(r.get("price_per_sheet_inr")),
    price_per_sqft_inr=_float(r.get("price_per_sqft_inr")), tier=_str(r.get("tier")),
    is_water_resistant=_bool(r.get("is_water_resistant")),
    is_termite_resistant=_bool(r.get("is_termite_resistant")),
)

def map_laminate(r): return CatalogLaminate(
    catalog_ref_id=r["laminate_id"], brand_ref_id=_str(r.get("brand_id")),
    brand_name=_str(r.get("brand_name")), product_line=_str(r.get("product_line")),
    thickness_mm=_float(r.get("thickness_mm")), finish=_str(r.get("finish")),
    finish_category=_str(r.get("finish_category")), color_name=_str(r.get("color_name")),
    color_code=_str(r.get("color_code")), hex_color=_str(r.get("hex_color")),
    size_ft=_str(r.get("size_ft")), sqft_per_sheet=_float(r.get("sqft_per_sheet")),
    price_per_sheet_inr=_float(r.get("price_per_sheet_inr")),
    price_per_sqft_inr=_float(r.get("price_per_sqft_inr")),
    tier=_str(r.get("tier")), application=_str(r.get("application")),
)

def map_veneer(r): return CatalogVeneer(
    catalog_ref_id=r["veneer_id"], brand_ref_id=_str(r.get("brand_id")),
    brand_name=_str(r.get("brand_name")), species=_str(r.get("species")),
    origin=_str(r.get("origin")), veneer_type=_str(r.get("veneer_type")),
    grain_pattern=_str(r.get("grain_pattern")), thickness_mm=_float(r.get("thickness_mm")),
    size_ft=_str(r.get("size_ft")), sqft_per_sheet=_float(r.get("sqft_per_sheet")),
    color_tone=_str(r.get("color_tone")),
    price_per_sheet_inr=_float(r.get("price_per_sheet_inr")),
    price_per_sqft_inr=_float(r.get("price_per_sqft_inr")),
    tier=_str(r.get("tier")), application=_str(r.get("application")),
)

def map_hardware(r): return CatalogHardware(
    catalog_ref_id=r["hardware_id"], brand_ref_id=_str(r.get("brand_id")),
    brand_name=_str(r.get("brand_name")), category=_str(r.get("category")),
    sub_category=_str(r.get("sub_category")), product_name=r["product_name"],
    size_mm=_str(r.get("size_mm")), finish=_str(r.get("finish")),
    load_capacity_kg=_float(r.get("load_capacity_kg")),
    opening_angle_deg=_float(r.get("opening_angle_deg")),
    unit=_str(r.get("unit")), price_per_unit_inr=_float(r.get("price_per_unit_inr")),
    tier=_str(r.get("tier")), application=_str(r.get("application")),
)

def map_paint(r): return CatalogPaint(
    catalog_ref_id=r["paint_id"], brand_ref_id=_str(r.get("brand_id")),
    brand_name=_str(r.get("brand_name")), product_line=_str(r.get("product_line")),
    finish=_str(r.get("finish")), shade_name=_str(r.get("shade_name")),
    shade_code=_str(r.get("shade_code")), hex_color=_str(r.get("hex_color")),
    color_family=_str(r.get("color_family")), application=_str(r.get("application")),
    pack_size_ltr=_float(r.get("pack_size_ltr")),
    price_per_pack_inr=_float(r.get("price_per_pack_inr")),
    price_per_ltr_inr=_float(r.get("price_per_ltr_inr")),
    coverage_sqft_per_ltr=_float(r.get("coverage_sqft_per_ltr")),
    voc_level=_str(r.get("voc_level")), washable=_bool(r.get("washable")),
    tier=_str(r.get("tier")),
)

def map_tile(r): return CatalogTile(
    catalog_ref_id=r["tile_id"], brand_ref_id=_str(r.get("brand_id")),
    brand_name=_str(r.get("brand_name")), product_line=_str(r.get("product_line")),
    tile_type=_str(r.get("tile_type")), application=_str(r.get("application")),
    size_mm=_str(r.get("size_mm")), thickness_mm=_float(r.get("thickness_mm")),
    finish=_str(r.get("finish")), design_family=_str(r.get("design_family")),
    design_name=_str(r.get("design_name")), color_primary=_str(r.get("color_primary")),
    sqft_per_box=_float(r.get("sqft_per_box")), pieces_per_box=_int(r.get("pieces_per_box")),
    price_per_sqft_inr=_float(r.get("price_per_sqft_inr")),
    price_per_box_inr=_float(r.get("price_per_box_inr")),
    tier=_str(r.get("tier")), pei_rating=_int(r.get("pei_rating")),
    anti_skid=_bool(r.get("anti_skid")),
)

def map_sanitary(r): return CatalogSanitaryware(
    catalog_ref_id=r["sanitary_id"], brand_ref_id=_str(r.get("brand_id")),
    brand_name=_str(r.get("brand_name")), product_line=_str(r.get("product_line")),
    category=_str(r.get("category")), sub_category=_str(r.get("sub_category")),
    product_code=_str(r.get("product_code")), product_name=r["product_name"],
    finish=_str(r.get("finish")), mounting=_str(r.get("mounting")),
    material=_str(r.get("material")),
    price_per_unit_inr=_float(r.get("price_per_unit_inr")),
    tier=_str(r.get("tier")), warranty_years=_int(r.get("warranty_years")),
)

def map_lighting(r): return CatalogLighting(
    catalog_ref_id=r["light_id"], brand_ref_id=_str(r.get("brand_id")),
    brand_name=_str(r.get("brand_name")), product_line=_str(r.get("product_line")),
    category=_str(r.get("category")), mounting=_str(r.get("mounting")),
    product_name=r["product_name"], wattage_w=_float(r.get("wattage_w")),
    lumens=_int(r.get("lumens")), cct_k=_int(r.get("cct_k")),
    cct_name=_str(r.get("cct_name")), beam_angle_deg=_int(r.get("beam_angle_deg")),
    size_mm=_str(r.get("size_mm")), cri=_int(r.get("cri")),
    driver=_str(r.get("driver")), dimmable=_bool(r.get("dimmable")),
    ip_rating=_str(r.get("ip_rating")),
    price_per_unit_inr=_float(r.get("price_per_unit_inr")),
    tier=_str(r.get("tier")),
)

def map_appliance(r): return CatalogAppliance(
    catalog_ref_id=r["appliance_id"], brand_ref_id=_str(r.get("brand_id")),
    brand_name=_str(r.get("brand_name")), category=_str(r.get("category")),
    sub_category=_str(r.get("sub_category")), model_code=_str(r.get("model_code")),
    product_name=r["product_name"], size_mm=_str(r.get("size_mm")),
    capacity=_str(r.get("capacity")), power_w=_int(r.get("power_w")),
    warranty_years=_int(r.get("warranty_years")),
    price_per_unit_inr=_float(r.get("price_per_unit_inr")),
    tier=_str(r.get("tier")), mounting=_str(r.get("mounting")),
)

def map_fabric(r): return CatalogFabricFurnishing(
    catalog_ref_id=r["fabric_id"], brand_name=_str(r.get("brand_name")),
    category=_str(r.get("category")), sub_category=_str(r.get("sub_category")),
    product_name=r["product_name"],
    material_composition=_str(r.get("material_composition")),
    pattern=_str(r.get("pattern")), color_name=_str(r.get("color_name")),
    hex_color=_str(r.get("hex_color")), width_mm=_int(r.get("width_mm")),
    gsm=_int(r.get("gsm")), unit=_str(r.get("unit")),
    price_per_unit_inr=_float(r.get("price_per_unit_inr")),
    tier=_str(r.get("tier")), application=_str(r.get("application")),
    is_washable=_bool(r.get("is_washable")),
)

def map_false_ceiling(r): return CatalogFalseCeiling(
    catalog_ref_id=r["fc_id"], brand_name=_str(r.get("brand_name")),
    category=_str(r.get("category")), sub_category=_str(r.get("sub_category")),
    product_name=r["product_name"], thickness_mm=_float(r.get("thickness_mm")),
    size_mm=_str(r.get("size_mm")), sqft_per_sheet=_float(r.get("sqft_per_sheet")),
    unit=_str(r.get("unit")), price_per_unit_inr=_float(r.get("price_per_unit_inr")),
    price_per_sqft_inr=_float(r.get("price_per_sqft_inr")),
    application=_str(r.get("application")), tier=_str(r.get("tier")),
    fire_rating_min=_int(r.get("fire_rating_min")),
    material_composition=_str(r.get("material_composition")),
)

def map_flooring(r): return CatalogFlooring(
    catalog_ref_id=r["flooring_id"], brand_name=_str(r.get("brand_name")),
    category=_str(r.get("category")), sub_category=_str(r.get("sub_category")),
    product_name=r["product_name"], design_name=_str(r.get("design_name")),
    plank_size_mm=_str(r.get("plank_size_mm")),
    thickness_mm=_float(r.get("thickness_mm")), ac_rating=_int(r.get("ac_rating")),
    sqft_per_box=_float(r.get("sqft_per_box")),
    price_per_sqft_inr=_float(r.get("price_per_sqft_inr")),
    price_per_box_inr=_float(r.get("price_per_box_inr")),
    tier=_str(r.get("tier")), application=_str(r.get("application")),
    installation=_str(r.get("installation")),
)

def map_accessory(r): return CatalogModularAccessory(
    catalog_ref_id=r["accessory_id"], brand_ref_id=_str(r.get("brand_id")),
    brand_name=_str(r.get("brand_name")), category=_str(r.get("category")),
    sub_category=_str(r.get("sub_category")), product_name=r["product_name"],
    cabinet_width_mm=_int(r.get("cabinet_width_mm")), finish=_str(r.get("finish")),
    material=_str(r.get("material")), unit=_str(r.get("unit")),
    price_per_unit_inr=_float(r.get("price_per_unit_inr")),
    tier=_str(r.get("tier")), application=_str(r.get("application")),
)

def map_plumbing(r): return CatalogPlumbing(
    catalog_ref_id=r["pipe_id"], brand_name=_str(r.get("brand_name")),
    category=_str(r.get("category")), sub_category=_str(r.get("sub_category")),
    material=_str(r.get("material")), application=_str(r.get("application")),
    diameter_inch=_str(r.get("diameter_inch")), diameter_mm=_float(r.get("diameter_mm")),
    schedule=_str(r.get("schedule")), length_m=_float(r.get("length_m")),
    unit=_str(r.get("unit")), price_per_unit_inr=_float(r.get("price_per_unit_inr")),
    price_per_pipe_inr=_float(r.get("price_per_pipe_inr")),
    tier=_str(r.get("tier")),
    working_pressure_bar=_float(r.get("working_pressure_bar")),
    product_name=r["product_name"],
)

def map_electrical(r): return CatalogElectrical(
    catalog_ref_id=r["electrical_id"], brand_ref_id=_str(r.get("brand_id")),
    brand_name=_str(r.get("brand_name")), category=_str(r.get("category")),
    sub_category=_str(r.get("sub_category")), product_line=_str(r.get("product_line")),
    product_name=r["product_name"], rating=_str(r.get("rating")),
    color=_str(r.get("color")), pole_count=_int(r.get("pole_count")),
    unit=_str(r.get("unit")), price_per_unit_inr=_float(r.get("price_per_unit_inr")),
    tier=_str(r.get("tier")), application=_str(r.get("application")),
)

def map_adhesive(r): return CatalogAdhesive(
    catalog_ref_id=r["adhesive_id"], brand_name=_str(r.get("brand_name")),
    category=_str(r.get("category")), sub_category=_str(r.get("sub_category")),
    product_name=r["product_name"], pack_size=_str(r.get("pack_size")),
    unit=_str(r.get("unit")), price_per_unit_inr=_float(r.get("price_per_unit_inr")),
    coverage_per_unit=_str(r.get("coverage_per_unit")),
    application=_str(r.get("application")), tier=_str(r.get("tier")),
    set_time_min=_int(r.get("set_time_min")),
)

def map_bom(r): return CatalogElementBoM(
    catalog_ref_id=r["bom_id"], element_ref_id=_str(r.get("element_id")),
    element_name=_str(r.get("element_name")),
    material_category=_str(r.get("material_category")),
    material_sub_type=_str(r.get("material_sub_type")),
    role=_str(r.get("role")), quantity=_float(r.get("quantity")),
    unit=_str(r.get("unit")), is_optional=_bool(r.get("is_optional")),
    notes=_str(r.get("notes")),
)

def map_pricing_tier(r): return CatalogPricingTier(
    catalog_ref_id=r["tier_id"], element_ref_id=_str(r.get("element_id")),
    element_name=_str(r.get("element_name")), tier=_str(r.get("tier")),
    board_choice=_str(r.get("board_choice")),
    laminate_choice=_str(r.get("laminate_choice")),
    hardware_choice=_str(r.get("hardware_choice")),
    accessory_choice=_str(r.get("accessory_choice")),
    estimated_cost_inr=_float(r.get("estimated_cost_inr")),
    estimated_timeline_days=_int(r.get("estimated_timeline_days")),
    description=_str(r.get("description")),
)


# ── sheet definitions (sheet_number, name_label, mapper) ─────────────────────

SHEETS = [
    (2,  "01_Brands",                    map_brand),
    (3,  "02_Rooms",                     map_room),
    (4,  "03_Furniture_Elements",        map_element),
    (5,  "04_Units_Conversion",          map_unit),
    (6,  "05_Materials_Master",          map_material),
    (7,  "06_Boards_Catalog",            map_board),
    (8,  "07_Laminates_Catalog",         map_laminate),
    (9,  "08_Veneers_Catalog",           map_veneer),
    (10, "09_Hardware_Catalog",          map_hardware),
    (11, "10_Paints_Shades",             map_paint),
    (12, "11_Tiles_Catalog",             map_tile),
    (13, "12_Sanitaryware",              map_sanitary),
    (14, "13_Lighting_Catalog",          map_lighting),
    (15, "14_Appliances_Kitchen",        map_appliance),
    (16, "15_Fabric_Furnishing",         map_fabric),
    (17, "16_False_Ceiling",             map_false_ceiling),
    (18, "17_Flooring_Alternate",        map_flooring),
    (19, "18_Modular_Accessories",       map_accessory),
    (20, "19_Plumbing_Pipes",            map_plumbing),
    (21, "20_Electrical_Items",          map_electrical),
    (22, "21_Adhesives_Consumables",     map_adhesive),
    (23, "22_Element_Composition_BoM",   map_bom),
    (24, "23_Pricing_Tiers",             map_pricing_tier),
]

BATCH_SIZE = 200


async def seed(session: AsyncSession, zf: zipfile.ZipFile) -> None:
    total = 0
    for sheet_num, label, mapper in SHEETS:
        rows = _parse_sheet(zf, sheet_num)
        objects = []
        errors = 0
        for r in rows:
            try:
                objects.append(mapper(r))
            except Exception as e:
                errors += 1
                if errors <= 3:
                    print(f"  [warn] {label} row skipped: {e} — {r}")

        # bulk insert in batches
        for i in range(0, len(objects), BATCH_SIZE):
            session.add_all(objects[i : i + BATCH_SIZE])
            await session.flush()

        await session.commit()
        count = len(objects)
        total += count
        status = f"({errors} skipped)" if errors else ""
        print(f"  ✓  {label:<35} {count:>5} rows {status}")

    print(f"\n  Total rows inserted: {total}")


async def main() -> None:
    if not XLSX_PATH.exists():
        print(f"ERROR: xlsx not found at {XLSX_PATH}")
        sys.exit(1)

    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    print(f"Loading catalog from: {XLSX_PATH}\n")
    with zipfile.ZipFile(XLSX_PATH) as zf:
        async with SessionLocal() as session:
            await seed(session, zf)

    await engine.dispose()
    print("\nDone.")


if __name__ == "__main__":
    asyncio.run(main())
