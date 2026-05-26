"""
Room Builder Catalog models — global reference data, not tenant-scoped.
Loaded once from room_builder_catalog.xlsx and shared across all orgs.
"""
from __future__ import annotations

from typing import Optional
from sqlalchemy import Boolean, Float, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDMixin


class CatalogBrand(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_brands"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    brand_name: Mapped[str] = mapped_column(String(255), nullable=False)
    origin_country: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    tier: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    primary_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)


class CatalogRoom(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_rooms"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    room_name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    min_sqft: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    max_sqft: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class CatalogFurnitureElement(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_furniture_elements"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    room_ref_id: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, index=True)
    room_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    element_name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    typical_qty: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    is_modular: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    # Dimension & specification defaults (added in migration a3c1d2e4f5b6)
    work_category: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    default_length_ft: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    default_width_ft: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    default_height_ft: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    default_unit: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    default_material: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    default_finish: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    # Relevance & variant grouping (added in migration b5d6e7f8a9b0)
    relevance_tier: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    variant_group: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    variant_label: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    # Display category for Room Builder navigation (added in migration c1e2f3a4b5c6)
    # Values: 'SEATING' | 'STORAGE' | 'SURFACE' | 'WALL' | 'CEILING' | 'LIGHTING' | 'FLOORING'
    display_category: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    # Pricing & measurement spec (added in migration e2f3a4b5c6d7)
    item_code: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    pricing_type: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    measurement_formula: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    default_depth_ft: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    default_area_sqft: Mapped[Optional[float]] = mapped_column(Float, nullable=True)


class CatalogUnit(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_units"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    unit_name: Mapped[str] = mapped_column(String(100), nullable=False)
    unit_symbol: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    base_unit: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    conversion_to_base: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    dimension_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    applies_to: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)


class CatalogMaterialMaster(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_materials_master"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    sub_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    representative_name: Mapped[str] = mapped_column(String(255), nullable=False)
    brand_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    tier: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    unit: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    base_price_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    selling_price_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    markup_percent: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    sku_reference: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    usage_frequency: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    typical_application: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    stock_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class CatalogBoard(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_boards"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    brand_ref_id: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, index=True)
    brand_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    product_line: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    board_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    grade: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    thickness_mm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    size_ft: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    sqft_per_sheet: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    core_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    application: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    price_per_sheet_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    price_per_sqft_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 4), nullable=True)
    tier: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    is_water_resistant: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_termite_resistant: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class CatalogLaminate(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_laminates"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    brand_ref_id: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, index=True)
    brand_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    product_line: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    thickness_mm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    finish: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    finish_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    color_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    color_code: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    hex_color: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    size_ft: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    sqft_per_sheet: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    price_per_sheet_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    price_per_sqft_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 4), nullable=True)
    tier: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    application: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class CatalogVeneer(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_veneers"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    brand_ref_id: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, index=True)
    brand_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    species: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    origin: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    veneer_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    grain_pattern: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    thickness_mm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    size_ft: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    sqft_per_sheet: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    color_tone: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    price_per_sheet_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    price_per_sqft_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 4), nullable=True)
    tier: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    application: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class CatalogHardware(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_hardware"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    brand_ref_id: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, index=True)
    brand_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    sub_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    size_mm: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    finish: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    load_capacity_kg: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    opening_angle_deg: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    unit: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    price_per_unit_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    tier: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    application: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class CatalogPaint(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_paints"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    brand_ref_id: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, index=True)
    brand_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    product_line: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    finish: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    shade_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    shade_code: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    hex_color: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    color_family: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    application: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    pack_size_ltr: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    price_per_pack_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    price_per_ltr_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    coverage_sqft_per_ltr: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    voc_level: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    washable: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    tier: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)


class CatalogTile(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_tiles"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    brand_ref_id: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, index=True)
    brand_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    product_line: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    tile_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    application: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    size_mm: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    thickness_mm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    finish: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    design_family: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    design_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    color_primary: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    sqft_per_box: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    pieces_per_box: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    price_per_sqft_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    price_per_box_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    tier: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    pei_rating: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    anti_skid: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class CatalogSanitaryware(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_sanitaryware"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    brand_ref_id: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, index=True)
    brand_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    product_line: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    sub_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    product_code: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    finish: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    mounting: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    material: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    price_per_unit_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    tier: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    warranty_years: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)


class CatalogLighting(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_lighting"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    brand_ref_id: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, index=True)
    brand_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    product_line: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    mounting: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    wattage_w: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    lumens: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    cct_k: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    cct_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    beam_angle_deg: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    size_mm: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    cri: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    driver: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    dimmable: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    ip_rating: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    price_per_unit_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    tier: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)


class CatalogAppliance(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_appliances"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    brand_ref_id: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, index=True)
    brand_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    sub_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    model_code: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    size_mm: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    capacity: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    power_w: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    warranty_years: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    price_per_unit_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    tier: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    mounting: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)


class CatalogFabricFurnishing(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_fabric_furnishing"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    brand_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    sub_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    material_composition: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    pattern: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    color_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    hex_color: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    width_mm: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    gsm: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    unit: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    price_per_unit_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    tier: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    application: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_washable: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class CatalogFalseCeiling(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_false_ceiling"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    brand_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    sub_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    thickness_mm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    size_mm: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    sqft_per_sheet: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    unit: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    price_per_unit_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    price_per_sqft_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 4), nullable=True)
    application: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    tier: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    fire_rating_min: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    material_composition: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)


class CatalogFlooring(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_flooring"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    brand_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    sub_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    design_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    plank_size_mm: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    thickness_mm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    ac_rating: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    sqft_per_box: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    price_per_sqft_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    price_per_box_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    tier: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    application: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    installation: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)


class CatalogModularAccessory(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_modular_accessories"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    brand_ref_id: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, index=True)
    brand_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    sub_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    cabinet_width_mm: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    finish: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    material: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    unit: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    price_per_unit_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    tier: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    application: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class CatalogPlumbing(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_plumbing"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    brand_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    sub_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    material: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    application: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    diameter_inch: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    diameter_mm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    schedule: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    length_m: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    unit: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    price_per_unit_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    price_per_pipe_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    tier: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    working_pressure_bar: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)


class CatalogElectrical(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_electrical"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    brand_ref_id: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, index=True)
    brand_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    sub_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    product_line: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    rating: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    color: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    pole_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    unit: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    price_per_unit_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    tier: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    application: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class CatalogAdhesive(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_adhesives"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    brand_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    sub_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    pack_size: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    unit: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    price_per_unit_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    coverage_per_unit: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    application: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    tier: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    set_time_min: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)


class CatalogRoomItem(Base, UUIDMixin, TimestampMixin):
    """Selectable items within a room (e.g. Shoe Rack, Console Unit)."""

    __tablename__ = "catalog_room_items"

    room_ref_id: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    room_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    item_name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    icon_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    display_order: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class CatalogRoomItemVariant(Base, UUIDMixin, TimestampMixin):
    """A specific variant of a room item with prices for all four budget tiers."""

    __tablename__ = "catalog_room_item_variants"

    room_item_id: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    item_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    variant_name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    # FIXED = single fixed price | AREA = price scales with dimensions (sqft)
    pricing_type: Mapped[str] = mapped_column(String(20), nullable=False, default="FIXED")
    default_width_ft: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    default_height_ft: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    essential_price: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    standard_price: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    premium_price: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    luxury_price: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    display_order: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class CatalogWizardMaterial(Base, UUIDMixin, TimestampMixin):
    """Board / carcass material options shown in the quote wizard.

    price_adjustment_per_sqft: positive = adds to base price, negative = deducts,
    0 = base (Included). The essential-tier material is the zero-adjustment baseline.
    """

    __tablename__ = "catalog_wizard_materials"

    material_name: Mapped[str] = mapped_column(String(255), nullable=False)
    tier: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    unit: Mapped[str] = mapped_column(String(20), nullable=False, default="sqft")
    price_adjustment_per_sqft: Mapped[float] = mapped_column(
        Numeric(10, 2), nullable=False, default=0
    )
    is_base: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    display_order: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class CatalogWizardFinish(Base, UUIDMixin, TimestampMixin):
    """Surface finish options shown in the quote wizard.

    price_adjustment_per_sqft: negative = cheaper than acrylic base,
    positive = more expensive, 0 = base (Included / acrylic).
    """

    __tablename__ = "catalog_wizard_finishes"

    finish_name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    unit: Mapped[str] = mapped_column(String(20), nullable=False, default="sqft")
    price_adjustment_per_sqft: Mapped[float] = mapped_column(
        Numeric(10, 2), nullable=False, default=0
    )
    is_base: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    display_order: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class CatalogWizardHardware(Base, UUIDMixin, TimestampMixin):
    """Hardware tier options shown in the quote wizard.

    price_adjustment_per_item: negative = cheaper than premium base,
    0 = base (Premium imported / Included).
    """

    __tablename__ = "catalog_wizard_hardware"

    hardware_name: Mapped[str] = mapped_column(String(255), nullable=False)
    tier: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    unit: Mapped[str] = mapped_column(String(20), nullable=False, default="item")
    price_adjustment_per_item: Mapped[float] = mapped_column(
        Numeric(10, 2), nullable=False, default=0
    )
    is_base: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    display_order: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class CatalogItemAddon(Base, UUIDMixin, TimestampMixin):
    """Optional add-ons for a room item (e.g. Extra drawer, Profile light).

    Prices are stored per budget tier so they scale with the user's tier choice.
    unit: 'each' | 'running ft' | 'sqft' etc.
    """

    __tablename__ = "catalog_item_addons"

    room_item_id: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    addon_name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    unit: Mapped[str] = mapped_column(String(50), nullable=False, default="each")
    essential_price: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    standard_price: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    premium_price: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    luxury_price: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    display_order: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class CatalogElementBoM(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_element_bom"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    element_ref_id: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, index=True)
    element_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    material_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    material_sub_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    role: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    quantity: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    unit: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    is_optional: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class CatalogPricingTier(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "catalog_pricing_tiers"

    catalog_ref_id: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    element_ref_id: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, index=True)
    element_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    tier: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    board_choice: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    laminate_choice: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    hardware_choice: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    accessory_choice: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    estimated_cost_inr: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    estimated_timeline_days: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class CatalogAddon(Base, UUIDMixin, TimestampMixin):
    """Global add-ons available in the quote wizard (not tied to a specific room item).

    kind: 'piece' | 'sqft' | 'runft'
    Prices are per-unit for the chosen kind.
    """

    __tablename__ = "catalog_addons"

    addon_id: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    label: Mapped[str] = mapped_column(String(255), nullable=False)
    kind: Mapped[str] = mapped_column(String(20), nullable=False, default="piece")
    hint: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    essential_price: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    standard_price: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    premium_price: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    luxury_price: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    default_units: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    min_units: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    step: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, default=1)
    display_order: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
