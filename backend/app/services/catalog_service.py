"""Catalog data services — global reference data for pricing and materials."""
from collections import defaultdict
from typing import Any, Dict, List, Optional

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.catalog import (
    CatalogBoard,
    CatalogElementBoM,
    CatalogFurnitureElement,
    CatalogHardware,
    CatalogLaminate,
    CatalogMaterialMaster,
    CatalogPricingTier,
    CatalogRoom,
    CatalogRoomItem,
    CatalogRoomItemVariant,
    CatalogVeneer,
    CatalogTile,
    CatalogFlooring,
    CatalogFalseCeiling,
    CatalogPaint,
    CatalogLighting,
    CatalogAppliance,
    CatalogSanitaryware,
    CatalogElectrical,
    CatalogPlumbing,
    CatalogAdhesive,
    CatalogModularAccessory,
    CatalogFabricFurnishing,
    CatalogWizardMaterial,
    CatalogWizardFinish,
    CatalogWizardHardware,
)

# Maps catalog element_name → wizard item_key
_ELEMENT_TO_WIZARD_KEY: Dict[str, str] = {
    "TV Panel Unit": "tv_unit",
    "TV Unit with Storage": "tv_unit",
    "Wardrobe (3-door Hinged)": "wardrobe",
    "Wardrobe (Sliding 3-door)": "wardrobe",
    "Wardrobe (2-door Kids)": "wardrobe",
    "Dresser with Mirror": "dresser",
    "Vanity Mirror with Lights": "dresser",
    "Bookshelf": "bookshelf",
    "Bookshelf Open": "bookshelf",
    "Bookshelf (Wall-mounted)": "bookshelf",
    "Toy Storage Cabinet": "storage_cabinet",
    "Study Table with Drawer": "study_table",
    "Study Table with Hutch": "study_table",
    "Study Desk": "study_table",
    "False Ceiling (Gypsum)": "false_ceiling",
    "False Ceiling with Cove": "false_ceiling",
    "False Ceiling (Kids Theme)": "false_ceiling",
    "Crockery Display Unit": "crockery_unit",
    "Console Table": "console_table",
    "Feature Wall Paneling": "wall_panel",
    "Wall Paneling (Fluted)": "wall_panel",
    "Wall Mural / Wallpaper": "accent_wall",
    "Display Cabinet Wall-to-Wall": "storage_display",
    "Bed Back Upholstery": "bed_back_panel",
}

# Maps catalog tier label → wizard package key
_CATALOG_TIER_TO_PACKAGE: Dict[str, str] = {
    "Budget": "BASIC",
    "Standard": "STANDARD",
    "Premium": "PREMIUM",
    "Luxury": "LUXURY",
}


CATALOG_CATEGORIES = [
    "boards", "laminates", "veneers", "hardware", "paints", "tiles",
    "flooring", "false_ceiling", "lighting", "sanitaryware", "appliances",
    "fabric_furnishing", "electrical", "plumbing", "adhesives",
    "modular_accessories", "materials_master",
]

_CATEGORY_MODEL_MAP = {
    "boards":              CatalogBoard,
    "laminates":           CatalogLaminate,
    "veneers":             CatalogVeneer,
    "hardware":            CatalogHardware,
    "paints":              CatalogPaint,
    "tiles":               CatalogTile,
    "flooring":            CatalogFlooring,
    "false_ceiling":       CatalogFalseCeiling,
    "lighting":            CatalogLighting,
    "sanitaryware":        CatalogSanitaryware,
    "appliances":          CatalogAppliance,
    "fabric_furnishing":   CatalogFabricFurnishing,
    "electrical":          CatalogElectrical,
    "plumbing":            CatalogPlumbing,
    "adhesives":           CatalogAdhesive,
    "modular_accessories": CatalogModularAccessory,
    "materials_master":    CatalogMaterialMaster,
}


async def browse_catalog_products(
    category: str,
    db: AsyncSession,
    tier: Optional[str] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
) -> Dict[str, Any]:
    """Return paginated rows from any catalog table with optional tier + search filters."""
    model = _CATEGORY_MODEL_MAP.get(category)
    if not model:
        return {"items": [], "total": 0, "category": category}

    q = select(model)

    # Tier filter — all catalog tables have a `tier` column
    if tier:
        q = q.where(model.tier == tier)  # type: ignore[attr-defined]

    # Search — try product_name first, then brand_name, then representative_name
    if search:
        search_term = f"%{search}%"
        name_col = None
        for col in ("product_name", "representative_name", "shade_name", "design_name"):
            if hasattr(model, col):
                name_col = getattr(model, col)
                break
        brand_col = getattr(model, "brand_name", None)

        from sqlalchemy import or_, cast
        from sqlalchemy.types import String
        filters = []
        if name_col is not None:
            filters.append(name_col.ilike(search_term))
        if brand_col is not None:
            filters.append(brand_col.ilike(search_term))
        if filters:
            q = q.where(or_(*filters))

    # Count
    from sqlalchemy import func
    count_q = select(func.count()).select_from(q.subquery())
    total_result = await db.execute(count_q)
    total = total_result.scalar() or 0

    # Paginate
    q = q.offset(skip).limit(limit)
    rows = (await db.execute(q)).scalars().all()

    # Convert to dict via __dict__ (strip SQLAlchemy internals)
    items = []
    for row in rows:
        d = {k: v for k, v in row.__dict__.items() if not k.startswith("_")}
        # Coerce Decimal → float for JSON serialisation
        for k, v in d.items():
            try:
                from decimal import Decimal
                if isinstance(v, Decimal):
                    d[k] = float(v)
            except Exception:
                pass
        items.append(d)

    return {"items": items, "total": total, "category": category}


async def get_catalog_rooms(db: AsyncSession) -> List[Dict[str, Any]]:
    """Return all rooms from catalog_rooms ordered by room_name."""
    result = await db.execute(
        select(
            CatalogRoom.catalog_ref_id,
            CatalogRoom.room_name,
            CatalogRoom.category,
            CatalogRoom.min_sqft,
            CatalogRoom.max_sqft,
            CatalogRoom.description,
        ).order_by(CatalogRoom.room_name)
    )
    return [
        {
            "catalog_ref_id": row.catalog_ref_id,
            "room_name": row.room_name,
            "category": row.category,
            "min_sqft": float(row.min_sqft) if row.min_sqft is not None else None,
            "max_sqft": float(row.max_sqft) if row.max_sqft is not None else None,
            "description": row.description,
        }
        for row in result.all()
    ]


async def get_room_builder_items(room_ref_id: str, db: AsyncSession) -> List[Dict[str, Any]]:
    """Return furniture elements for a room enriched with BoM sub-components.

    Each element includes its default dimensions, material, finish, work_category,
    and a list of BoM sub-items (components like shelves, drawers, hardware).
    Used exclusively by the Room Builder modal.
    """
    elements_result = await db.execute(
        select(CatalogFurnitureElement).where(
            CatalogFurnitureElement.room_ref_id == room_ref_id
        ).order_by(CatalogFurnitureElement.element_name)
    )
    elements = elements_result.scalars().all()

    if not elements:
        return []

    element_ref_ids = [e.catalog_ref_id for e in elements]

    bom_result = await db.execute(
        select(CatalogElementBoM).where(
            CatalogElementBoM.element_ref_id.in_(element_ref_ids)
        ).order_by(CatalogElementBoM.element_ref_id, CatalogElementBoM.role)
    )
    bom_rows = bom_result.scalars().all()

    bom_by_element: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for row in bom_rows:
        if not row.element_ref_id:
            continue
        bom_by_element[row.element_ref_id].append({
            "catalog_ref_id": row.catalog_ref_id,
            "material_category": row.material_category,
            "material_sub_type": row.material_sub_type,
            "role": row.role,
            "quantity": float(row.quantity) if row.quantity is not None else None,
            "unit": row.unit,
            "is_optional": row.is_optional,
            "notes": row.notes,
        })

    return [
        {
            "catalog_ref_id": el.catalog_ref_id,
            "room_ref_id": el.room_ref_id,
            "element_name": el.element_name,
            "category": el.category,
            "work_category": el.work_category,
            "typical_qty": el.typical_qty,
            "is_modular": el.is_modular,
            "default_length_ft": el.default_length_ft,
            "default_width_ft": el.default_width_ft,
            "default_height_ft": el.default_height_ft,
            "default_unit": el.default_unit,
            "default_material": el.default_material,
            "default_finish": el.default_finish,
            "relevance_tier": el.relevance_tier,
            "variant_group": el.variant_group,
            "variant_label": el.variant_label,
            "display_category": el.display_category,
            "item_code": el.item_code,
            "pricing_type": el.pricing_type,
            "measurement_formula": el.measurement_formula,
            "default_depth_ft": el.default_depth_ft,
            "default_area_sqft": el.default_area_sqft,
            "bom_items": bom_by_element.get(el.catalog_ref_id, []),
        }
        for el in elements
    ]


async def get_furniture_elements(db: AsyncSession) -> List[Dict[str, Any]]:
    """Return all furniture elements from catalog_furniture_elements ordered by room then element name."""
    result = await db.execute(
        select(
            CatalogFurnitureElement.catalog_ref_id,
            CatalogFurnitureElement.room_ref_id,
            CatalogFurnitureElement.room_name,
            CatalogFurnitureElement.element_name,
            CatalogFurnitureElement.category,
            CatalogFurnitureElement.typical_qty,
            CatalogFurnitureElement.is_modular,
        ).order_by(CatalogFurnitureElement.room_name, CatalogFurnitureElement.element_name)
    )
    return [
        {
            "catalog_ref_id": row.catalog_ref_id,
            "room_ref_id": row.room_ref_id,
            "room_name": row.room_name,
            "element_name": row.element_name,
            "category": row.category,
            "typical_qty": row.typical_qty,
            "is_modular": row.is_modular,
        }
        for row in result.all()
    ]


async def get_wizard_pricing(db: AsyncSession) -> Dict[str, Dict[str, float]]:
    """Build a pricing map for the wizard from catalog_pricing_tiers.

    Returns: { wizard_item_key: { BASIC: price, STANDARD: price, PREMIUM: price, LUXURY: price } }
    When multiple catalog elements map to the same wizard key, prices are averaged per tier.
    """
    result = await db.execute(
        select(
            CatalogPricingTier.element_name,
            CatalogPricingTier.tier,
            CatalogPricingTier.estimated_cost_inr,
        ).where(CatalogPricingTier.estimated_cost_inr.isnot(None))
    )
    rows = result.all()

    # Accumulate sums and counts for averaging
    # Structure: { wizard_key: { package_key: [prices] } }
    accumulator: Dict[str, Dict[str, list]] = defaultdict(lambda: defaultdict(list))

    for element_name, tier_label, cost in rows:
        if not element_name or not tier_label:
            continue
        wizard_key = _ELEMENT_TO_WIZARD_KEY.get(element_name)
        package_key = _CATALOG_TIER_TO_PACKAGE.get(tier_label)
        if wizard_key and package_key and cost:
            accumulator[wizard_key][package_key].append(float(cost))

    # Average prices where multiple catalog entries map to the same key
    pricing_map: Dict[str, Dict[str, float]] = {}
    for wizard_key, tier_prices in accumulator.items():
        pricing_map[wizard_key] = {
            pkg: round(sum(prices) / len(prices))
            for pkg, prices in tier_prices.items()
            if prices
        }

    return pricing_map


# Maps catalog_materials_master.category → Room Builder material slot
_CATEGORY_TO_SLOT = {
    "Board": "boards",
    "Laminate": "finishes",
    "Veneer": "finishes",
    "Hardware": "hardware",
    "Tile": "countertops",
    "False Ceiling": "false_ceilings",
    "Paint": "paints",
}

# Wizard-package key → catalog tier label
_PACKAGE_TO_TIER = {
    "BASIC": "Budget",
    "STANDARD": "Standard",
    "PREMIUM": "Premium",
    "LUXURY": "Luxury",
}

# Catalog tier → wizard package (reverse)
_TIER_TO_PACKAGE = {v: k for k, v in _PACKAGE_TO_TIER.items()}


async def get_element_material_options(element_ref_id: str, db: AsyncSession) -> Dict[str, Any]:
    """Return material/finish/hardware catalog options for a specific element driven by its BOM.

    Looks at the element's BOM to find which material categories are needed, then queries
    the corresponding catalog tables (boards, laminates, hardware) to return relevant options.
    If the BOM specifies material_sub_type, options are filtered to match.
    """
    bom_result = await db.execute(
        select(CatalogElementBoM).where(CatalogElementBoM.element_ref_id == element_ref_id)
    )
    bom_rows = bom_result.scalars().all()

    # Collect required categories and sub_types from BOM
    board_sub_types: set[str] = set()
    laminate_sub_types: set[str] = set()
    hardware_sub_types: set[str] = set()
    needs_board = False
    needs_laminate = False
    needs_hardware = False

    for row in bom_rows:
        cat = (row.material_category or "").strip()
        sub = (row.material_sub_type or "").strip()
        if cat == "Board":
            needs_board = True
            if sub:
                board_sub_types.add(sub)
        elif cat in ("Laminate", "Veneer"):
            needs_laminate = True
            if sub:
                laminate_sub_types.add(sub)
        elif cat == "Hardware":
            needs_hardware = True
            if sub:
                hardware_sub_types.add(sub)

    result: Dict[str, Any] = {"material": [], "finish": [], "hardware": []}

    if needs_board:
        boards_q = await db.execute(
            select(CatalogBoard).order_by(CatalogBoard.board_type, CatalogBoard.brand_name)
        )
        for b in boards_q.scalars().all():
            if board_sub_types and b.board_type not in board_sub_types:
                continue
            result["material"].append({
                "value": b.catalog_ref_id,
                "label": f"{b.board_type} {int(b.thickness_mm or 18)}mm – {b.brand_name}",
                "sub_category": b.board_type,
                "tier": b.tier,
                "price": float(b.price_per_sqft_inr) if b.price_per_sqft_inr else 0.0,
            })

    if needs_laminate:
        lam_q = await db.execute(
            select(CatalogLaminate).order_by(CatalogLaminate.finish_category, CatalogLaminate.color_name)
        )
        for lam in lam_q.scalars().all():
            if laminate_sub_types and lam.finish not in laminate_sub_types and lam.finish_category not in laminate_sub_types:
                continue
            label = f"{lam.finish} {lam.color_name} – {lam.brand_name}"
            result["finish"].append({
                "value": lam.catalog_ref_id,
                "label": label,
                "sub_category": lam.finish_category or lam.finish,
                "tier": lam.tier,
                "price": float(lam.price_per_sqft_inr) if lam.price_per_sqft_inr else 0.0,
                "hex_color": lam.hex_color,
                "finish": lam.finish,
            })
        # Also include veneers if BOM mentions Veneer
        if any((row.material_category or "") == "Veneer" for row in bom_rows):
            ven_q = await db.execute(
                select(CatalogVeneer).order_by(CatalogVeneer.species, CatalogVeneer.brand_name)
            )
            for v in ven_q.scalars().all():
                result["finish"].append({
                    "value": v.catalog_ref_id,
                    "label": f"{v.species} Veneer {v.veneer_type} – {v.brand_name}",
                    "sub_category": f"{v.species} Veneer",
                    "tier": v.tier,
                    "price": float(v.price_per_sqft_inr) if v.price_per_sqft_inr else 0.0,
                    "hex_color": None,
                    "finish": "Veneer",
                })

    if needs_hardware:
        hw_q = await db.execute(
            select(CatalogHardware).order_by(CatalogHardware.sub_category, CatalogHardware.product_name)
        )
        for hw in hw_q.scalars().all():
            if hardware_sub_types and hw.sub_category not in hardware_sub_types:
                continue
            result["hardware"].append({
                "value": hw.catalog_ref_id,
                "label": f"{hw.product_name} – {hw.brand_name}",
                "sub_category": hw.sub_category,
                "tier": hw.tier,
                "price": float(hw.price_per_unit_inr) if hw.price_per_unit_inr else 0.0,
                "finish": hw.finish,
            })

    # Pricing tier estimates from catalog_pricing_tiers
    pricing_result = await db.execute(
        select(CatalogPricingTier).where(CatalogPricingTier.element_ref_id == element_ref_id)
    )
    pricing_tiers: Dict[str, Any] = {}
    for pt in pricing_result.scalars().all():
        if not pt.tier or not pt.estimated_cost_inr:
            continue
        pkg_key = _CATALOG_TIER_TO_PACKAGE.get(pt.tier, pt.tier)
        pricing_tiers[pkg_key] = {
            "estimated_cost_inr": float(pt.estimated_cost_inr),
            "board_choice": pt.board_choice,
            "laminate_choice": pt.laminate_choice,
            "hardware_choice": pt.hardware_choice,
            "accessory_choice": pt.accessory_choice,
            "timeline_days": pt.estimated_timeline_days,
            "description": pt.description,
        }
    result["pricing_tiers"] = pricing_tiers

    return result


async def get_room_materials_options(db: AsyncSession) -> Dict[str, Any]:
    """Return material options for the Room Builder materials panel.

    Queries catalog_wizard_materials, catalog_wizard_finishes, and
    catalog_wizard_hardware — the seeded wizard tables.
    Returns { boards, finishes, hardware, countertops, false_ceilings, paints }.
    """
    _tier_to_pkg = {
        "essential": "BASIC",
        "standard": "STANDARD",
        "premium": "PREMIUM",
        "luxury": "LUXURY",
        "economy": "BASIC",
        "soft_close": "PREMIUM",
    }

    mat_res = await db.execute(
        select(CatalogWizardMaterial)
        .where(CatalogWizardMaterial.is_active == True)
        .order_by(CatalogWizardMaterial.display_order)
    )
    fin_res = await db.execute(
        select(CatalogWizardFinish)
        .where(CatalogWizardFinish.is_active == True)
        .order_by(CatalogWizardFinish.display_order)
    )
    hw_res = await db.execute(
        select(CatalogWizardHardware)
        .where(CatalogWizardHardware.is_active == True)
        .order_by(CatalogWizardHardware.display_order)
    )

    boards = [
        {
            "sub_category": m.material_name,
            "category": "Board",
            "tier": m.tier or "standard",
            "package_key": _tier_to_pkg.get(m.tier or "", "STANDARD"),
            "label": m.material_name,
            "price": float(m.price_adjustment_per_sqft),
            "unit": m.unit or "sqft",
            "description": m.description,
            "is_base": m.is_base,
        }
        for m in mat_res.scalars().all()
    ]

    finishes = [
        {
            "sub_category": f.finish_name,
            "category": "Laminate",
            "tier": "standard",
            "package_key": "STANDARD",
            "label": f.finish_name,
            "price": float(f.price_adjustment_per_sqft),
            "unit": f.unit or "sqft",
            "description": f.description,
            "is_base": f.is_base,
        }
        for f in fin_res.scalars().all()
    ]

    hardware = [
        {
            "sub_category": h.hardware_name,
            "category": "Hardware",
            "tier": h.tier or "standard",
            "package_key": _tier_to_pkg.get(h.tier or "", "STANDARD"),
            "label": h.hardware_name,
            "price": float(h.price_adjustment_per_item),
            "unit": h.unit or "item",
            "description": h.description,
            "is_base": h.is_base,
        }
        for h in hw_res.scalars().all()
    ]

    return {
        "boards": boards,
        "finishes": finishes,
        "hardware": hardware,
        "countertops": [],
        "false_ceilings": [],
        "paints": [],
    }


async def get_room_items(room_ref_id: str, db: AsyncSession) -> List[Dict[str, Any]]:
    """Return catalog_room_items for a room, ordered by display_order."""
    result = await db.execute(
        select(CatalogRoomItem)
        .where(CatalogRoomItem.room_ref_id == room_ref_id, CatalogRoomItem.is_active == True)
        .order_by(CatalogRoomItem.display_order, CatalogRoomItem.item_name)
    )
    items = result.scalars().all()

    variant_counts: Dict[str, int] = {}
    if items:
        item_ids = [str(i.id) for i in items]
        vc_result = await db.execute(
            select(
                CatalogRoomItemVariant.room_item_id,
                CatalogRoomItemVariant.id,
            ).where(
                CatalogRoomItemVariant.room_item_id.in_(item_ids),
                CatalogRoomItemVariant.is_active == True,
            )
        )
        for row in vc_result.all():
            variant_counts[row.room_item_id] = variant_counts.get(row.room_item_id, 0) + 1

    return [
        {
            "id": str(i.id),
            "room_ref_id": i.room_ref_id,
            "room_name": i.room_name,
            "item_name": i.item_name,
            "description": i.description,
            "icon_name": i.icon_name,
            "display_order": i.display_order,
            "variant_count": variant_counts.get(str(i.id), 0),
        }
        for i in items
    ]


async def get_room_item_variants(room_item_id: str, db: AsyncSession) -> List[Dict[str, Any]]:
    """Return catalog_room_item_variants for a room item, ordered by display_order."""
    result = await db.execute(
        select(CatalogRoomItemVariant)
        .where(
            CatalogRoomItemVariant.room_item_id == room_item_id,
            CatalogRoomItemVariant.is_active == True,
        )
        .order_by(CatalogRoomItemVariant.display_order, CatalogRoomItemVariant.variant_name)
    )
    variants = result.scalars().all()
    return [
        {
            "id": str(v.id),
            "room_item_id": v.room_item_id,
            "item_name": v.item_name,
            "variant_name": v.variant_name,
            "description": v.description,
            "pricing_type": v.pricing_type,
            "default_width_ft": v.default_width_ft,
            "default_height_ft": v.default_height_ft,
            "essential_price": float(v.essential_price) if v.essential_price is not None else None,
            "standard_price": float(v.standard_price) if v.standard_price is not None else None,
            "premium_price": float(v.premium_price) if v.premium_price is not None else None,
            "luxury_price": float(v.luxury_price) if v.luxury_price is not None else None,
            "display_order": v.display_order,
        }
        for v in variants
    ]


async def get_wizard_options(db: AsyncSession) -> Dict[str, Any]:
    """Return wizard material, finish, and hardware adjustment options."""
    mat_result = await db.execute(
        select(CatalogWizardMaterial)
        .where(CatalogWizardMaterial.is_active == True)
        .order_by(CatalogWizardMaterial.display_order)
    )
    fin_result = await db.execute(
        select(CatalogWizardFinish)
        .where(CatalogWizardFinish.is_active == True)
        .order_by(CatalogWizardFinish.display_order)
    )
    hw_result = await db.execute(
        select(CatalogWizardHardware)
        .where(CatalogWizardHardware.is_active == True)
        .order_by(CatalogWizardHardware.display_order)
    )
    return {
        "materials": [
            {
                "id": str(m.id),
                "material_name": m.material_name,
                "tier": m.tier,
                "description": m.description,
                "unit": m.unit,
                "price_adjustment_per_sqft": float(m.price_adjustment_per_sqft),
                "is_base": m.is_base,
            }
            for m in mat_result.scalars().all()
        ],
        "finishes": [
            {
                "id": str(f.id),
                "finish_name": f.finish_name,
                "description": f.description,
                "unit": f.unit,
                "price_adjustment_per_sqft": float(f.price_adjustment_per_sqft),
                "is_base": f.is_base,
            }
            for f in fin_result.scalars().all()
        ],
        "hardware": [
            {
                "id": str(h.id),
                "hardware_name": h.hardware_name,
                "tier": h.tier,
                "description": h.description,
                "unit": h.unit,
                "price_adjustment_per_item": float(h.price_adjustment_per_item),
                "is_base": h.is_base,
            }
            for h in hw_result.scalars().all()
        ],
    }
