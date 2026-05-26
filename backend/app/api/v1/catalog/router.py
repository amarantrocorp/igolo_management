from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import AuthContext, get_tenant_session, role_required
from app.services import catalog_service

router = APIRouter()


@router.get(
    "/categories",
    response_model=List[str],
    status_code=status.HTTP_200_OK,
)
async def list_catalog_categories(
    ctx: AuthContext = Depends(role_required(["MANAGER", "SUPER_ADMIN"])),
):
    """Return all available catalog category keys."""
    return catalog_service.CATALOG_CATEGORIES


@router.get(
    "/products",
    response_model=Dict[str, Any],
    status_code=status.HTTP_200_OK,
)
async def browse_catalog_products(
    category: str = Query(..., description="One of: boards, laminates, hardware, paints, tiles, ..."),
    tier: Optional[str] = Query(None, description="Budget | Standard | Premium | Luxury"),
    search: Optional[str] = Query(None, description="Search product name or brand"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_tenant_session),
    ctx: AuthContext = Depends(role_required(["MANAGER", "SUPER_ADMIN"])),
):
    """Browse any catalog table with optional tier and search filters.

    Returns { items: [...], total: int, category: str }
    """
    return await catalog_service.browse_catalog_products(
        category=category, db=db, tier=tier, search=search, skip=skip, limit=limit
    )


@router.get(
    "/rooms",
    response_model=List[Dict[str, Any]],
    status_code=status.HTTP_200_OK,
)
async def get_catalog_rooms(
    db: AsyncSession = Depends(get_tenant_session),
    ctx: AuthContext = Depends(
        role_required(["BDE", "SALES", "MANAGER", "SUPER_ADMIN"])
    ),
):
    """Return all rooms from catalog_rooms for use in the quotation wizard room picker."""
    return await catalog_service.get_catalog_rooms(db=db)


@router.get(
    "/rooms/{room_ref_id}/builder-items",
    response_model=List[Dict[str, Any]],
    status_code=status.HTTP_200_OK,
)
async def get_room_builder_items(
    room_ref_id: str,
    db: AsyncSession = Depends(get_tenant_session),
    ctx: AuthContext = Depends(
        role_required(["BDE", "SALES", "MANAGER", "SUPER_ADMIN"])
    ),
):
    """Return furniture elements with sizes and BoM sub-components for the Room Builder modal.

    Elements include default L/W/H dimensions, material, finish, work_category,
    and BoM sub-items (shelves, drawers, hardware components) from catalog_element_bom.
    """
    return await catalog_service.get_room_builder_items(room_ref_id=room_ref_id, db=db)


@router.get(
    "/elements/{element_ref_id}/material-options",
    response_model=Dict[str, Any],
    status_code=status.HTTP_200_OK,
)
async def get_element_material_options(
    element_ref_id: str,
    db: AsyncSession = Depends(get_tenant_session),
    ctx: AuthContext = Depends(
        role_required(["BDE", "SALES", "MANAGER", "SUPER_ADMIN"])
    ),
):
    """Return material/finish/hardware catalog options for a specific element.

    Options are driven by the element's BOM composition — only categories and
    sub-types referenced in the BOM are returned.
    """
    return await catalog_service.get_element_material_options(element_ref_id=element_ref_id, db=db)


@router.get(
    "/rooms/{room_ref_id}/items",
    response_model=List[Dict[str, Any]],
    status_code=status.HTTP_200_OK,
)
async def get_room_items(
    room_ref_id: str,
    db: AsyncSession = Depends(get_tenant_session),
    ctx: AuthContext = Depends(role_required(["BDE", "SALES", "MANAGER", "SUPER_ADMIN"])),
):
    """Return catalog_room_items for a room (new wizard-item table)."""
    return await catalog_service.get_room_items(room_ref_id=room_ref_id, db=db)


@router.get(
    "/room-items/{room_item_id}/variants",
    response_model=List[Dict[str, Any]],
    status_code=status.HTTP_200_OK,
)
async def get_room_item_variants(
    room_item_id: str,
    db: AsyncSession = Depends(get_tenant_session),
    ctx: AuthContext = Depends(role_required(["BDE", "SALES", "MANAGER", "SUPER_ADMIN"])),
):
    """Return catalog_room_item_variants (with tier pricing) for a room item."""
    return await catalog_service.get_room_item_variants(room_item_id=room_item_id, db=db)


@router.get(
    "/wizard-options",
    response_model=Dict[str, Any],
    status_code=status.HTTP_200_OK,
)
async def get_wizard_options(
    db: AsyncSession = Depends(get_tenant_session),
    ctx: AuthContext = Depends(role_required(["BDE", "SALES", "MANAGER", "SUPER_ADMIN"])),
):
    """Return wizard material, finish, and hardware adjustment options from new tables."""
    return await catalog_service.get_wizard_options(db=db)


@router.get(
    "/furniture-elements",
    response_model=List[Dict[str, Any]],
    status_code=status.HTTP_200_OK,
)
async def get_furniture_elements(
    db: AsyncSession = Depends(get_tenant_session),
    ctx: AuthContext = Depends(
        role_required(["BDE", "SALES", "MANAGER", "SUPER_ADMIN"])
    ),
):
    """Return all furniture elements from catalog_furniture_elements for the wizard items step."""
    return await catalog_service.get_furniture_elements(db=db)


@router.get(
    "/materials-options",
    response_model=Dict[str, Any],
    status_code=status.HTTP_200_OK,
)
async def get_materials_options(
    db: AsyncSession = Depends(get_tenant_session),
    ctx: AuthContext = Depends(
        role_required(["BDE", "SALES", "MANAGER", "SUPER_ADMIN"])
    ),
):
    """Return catalog material options grouped by slot (boards, finishes, hardware,
    countertops, false_ceilings, paints) for the Room Builder smart materials panel.

    One representative product is returned per sub_category per tier so the
    frontend can render a clean picker without overwhelming the user.
    """
    return await catalog_service.get_room_materials_options(db=db)


@router.get(
    "/room-items/{room_item_id}/addons",
    response_model=List[Dict[str, Any]],
    status_code=status.HTTP_200_OK,
)
async def get_item_addons(
    room_item_id: str,
    db: AsyncSession = Depends(get_tenant_session),
    ctx: AuthContext = Depends(role_required(["BDE", "SALES", "MANAGER", "SUPER_ADMIN"])),
):
    """Return optional add-ons for a catalog room item, priced per tier."""
    from sqlalchemy import text
    result = await db.execute(
        text(
            """
            SELECT id, addon_name, description, unit,
                   essential_price, standard_price, premium_price, luxury_price,
                   display_order
            FROM   catalog_item_addons
            WHERE  room_item_id = :item_id AND is_active = TRUE
            ORDER  BY display_order NULLS LAST, addon_name
            """
        ),
        {"item_id": room_item_id},
    )
    rows = result.mappings().all()
    return [dict(r) for r in rows]


@router.get(
    "/addons",
    response_model=List[Dict[str, Any]],
    status_code=status.HTTP_200_OK,
)
async def get_global_addons(
    db: AsyncSession = Depends(get_tenant_session),
    ctx: AuthContext = Depends(role_required(["BDE", "SALES", "MANAGER", "SUPER_ADMIN"])),
):
    """Return all global catalog add-ons (room-level, not tied to a specific item)."""
    from sqlalchemy import text
    result = await db.execute(
        text(
            """
            SELECT id, addon_id, label, kind, hint,
                   essential_price, standard_price, premium_price, luxury_price,
                   default_units, min_units, step, display_order
            FROM   catalog_addons
            WHERE  is_active = TRUE
            ORDER  BY display_order NULLS LAST, label
            """
        )
    )
    rows = result.mappings().all()
    return [dict(r) for r in rows]
