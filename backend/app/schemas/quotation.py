from datetime import datetime
from decimal import Decimal
from typing import Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.quotation import QuoteStatus
from app.schemas.crm import LeadResponse


class QuoteItemCreate(BaseModel):
    inventory_item_id: Optional[UUID] = None
    description: str
    quantity: float = Field(..., ge=0, le=999999)
    unit: str = "nos"
    unit_price: Decimal = Field(..., ge=0, le=9999999999)
    markup_percentage: float = Field(default=0.0, ge=0, le=1000)


class QuoteItemResponse(BaseModel):
    id: UUID
    inventory_item_id: Optional[UUID]
    description: str
    quantity: float
    unit: str
    unit_price: Decimal
    markup_percentage: float
    final_price: Decimal

    model_config = {"from_attributes": True}


class QuoteRoomCreate(BaseModel):
    name: str
    area_sqft: Optional[float] = None
    items: List[QuoteItemCreate] = []


class QuoteRoomResponse(BaseModel):
    id: UUID
    name: str
    area_sqft: Optional[float]
    items: List[QuoteItemResponse] = []

    model_config = {"from_attributes": True}


class QuotationCreate(BaseModel):
    lead_id: UUID
    notes: Optional[str] = None
    cover_image_url: Optional[str] = None
    valid_until: Optional[datetime] = None
    rooms: List[QuoteRoomCreate] = []
    # Wizard metadata
    package_type: Optional[str] = None
    property_type: Optional[str] = None
    flat_size_sqft: Optional[float] = None
    city: Optional[str] = None
    budget_range: Optional[str] = None
    floor_plan_url: Optional[str] = None
    total_amount: Optional[Decimal] = None
    wizard_state: Optional[dict] = None


class QuotationUpdate(BaseModel):
    notes: Optional[str] = None
    cover_image_url: Optional[str] = None
    valid_until: Optional[datetime] = None
    status: Optional[QuoteStatus] = None


class WizardDraftSave(BaseModel):
    """Payload for creating or updating a wizard draft. All fields optional except wizard_state."""
    quote_id: Optional[UUID] = None          # If provided, update existing draft
    lead_id: Optional[UUID] = None           # Required only when creating a new draft
    package_type: Optional[str] = None
    property_type: Optional[str] = None
    flat_size_sqft: Optional[float] = None
    city: Optional[str] = None
    budget_range: Optional[str] = None
    floor_plan_url: Optional[str] = None
    total_amount: Optional[Decimal] = None
    notes: Optional[str] = None
    wizard_state: dict                        # Full Zustand state snapshot (required)


class WizardDraftResponse(BaseModel):
    quote_id: UUID
    status: QuoteStatus

    model_config = {"from_attributes": True}


class WizardPricingResponse(BaseModel):
    """Catalog-backed pricing map for the quotation wizard.

    pricing_map keys are wizard item keys (e.g. "wardrobe", "tv_unit").
    Values are per-package total estimated costs in INR.
    """
    pricing_map: Dict[str, Dict[str, float]]


class QuotationResponse(BaseModel):
    id: UUID
    lead_id: UUID
    lead: Optional["LeadResponse"] = None
    version: int
    total_amount: Decimal
    status: QuoteStatus
    valid_until: Optional[datetime]
    notes: Optional[str]
    cover_image_url: Optional[str] = None
    created_by_id: UUID
    project_id: Optional[UUID] = None
    rooms: List[QuoteRoomResponse] = []
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
