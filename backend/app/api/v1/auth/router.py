from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.security import get_auth_context, get_current_user, AuthContext, oauth2_scheme
from app.db.session import get_db
from app.models.organization import OrgMembership
from app.models.user import User
from app.schemas.auth import (
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    LoginResponse,
    ResetPasswordRequest,
    Token,
    TokenRefresh,
)
from app.schemas.organization import OrgSwitchRequest
from app.schemas.user import UserWithOrgResponse, OrgMembershipBrief
from app.schemas.org import (
    AcceptInviteRequest,
    AcceptInviteResponse,
    InviteInfoResponse,
)
from app.services import auth_service, org_service
from app.api.v1.auth.register import router as register_router

router = APIRouter()
router.include_router(register_router)


@router.post(
    "/token",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
)
async def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    tenant_slug: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """OAuth2 password flow login. Returns access + refresh token pair with org context.

    Tenant slug can come from:
    1. Query parameter (?tenant_slug=xxx)
    2. X-Tenant-Slug header (mobile app)
    3. Subdomain middleware (web frontend) via request.state

    If tenant_slug is provided, the user must belong to that org.
    If no tenant_slug (main domain login), only platform admins are allowed.
    """
    if len(form_data.password) > 128:
        raise HTTPException(
            status_code=422, detail="Password too long (max 128 characters)"
        )

    # Resolve tenant slug from multiple sources
    resolved_slug = tenant_slug
    if not resolved_slug:
        resolved_slug = request.headers.get("x-tenant-slug")
    if not resolved_slug:
        resolved_slug = getattr(request.state, "tenant_slug", None)

    return await auth_service.authenticate_user(
        email=form_data.username,
        password=form_data.password,
        db=db,
        tenant_slug=resolved_slug,
    )


@router.post("/select-org", response_model=Token, status_code=status.HTTP_200_OK)
async def select_org(
    payload: OrgSwitchRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """After login with multiple orgs, user picks one. Returns full token with org_id."""
    return await auth_service.select_org(
        user=current_user,
        org_id=payload.org_id,
        db=db,
    )


@router.post("/switch-org", response_model=Token, status_code=status.HTTP_200_OK)
async def switch_org(
    payload: OrgSwitchRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Switch active organization. Validates membership and issues new token."""
    return await auth_service.switch_org(
        user=current_user,
        org_id=payload.org_id,
        db=db,
    )


@router.post("/refresh", response_model=Token, status_code=status.HTTP_200_OK)
async def refresh_token(
    payload: TokenRefresh,
    db: AsyncSession = Depends(get_db),
):
    """Exchange a valid refresh token for a new access + refresh token pair."""
    return await auth_service.refresh_tokens(
        refresh_token_str=payload.refresh_token,
        db=db,
    )


@router.get("/me", response_model=UserWithOrgResponse, status_code=status.HTTP_200_OK)
async def get_current_user_profile(
    request: Request,
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
):
    """Return the profile of the currently authenticated user with org context.

    Platform admins without an org context receive a partial profile.
    """
    from app.core.security import decode_token
    from app.models.user import User as UserModel, UserRole as UR

    payload = decode_token(token)
    user_id = payload.get("sub")
    org_id_str = payload.get("org_id")

    result = await db.execute(select(UserModel).where(UserModel.id == UUID(user_id)))
    user = result.scalar_one_or_none()
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found or inactive")

    # Fetch all active memberships
    mem_result = await db.execute(
        select(OrgMembership)
        .options(selectinload(OrgMembership.organization))
        .where(
            OrgMembership.user_id == user.id,
            OrgMembership.is_active == True,  # noqa: E712
        )
    )
    memberships = mem_result.scalars().all()

    org_briefs = [
        OrgMembershipBrief(
            id=m.id,
            org_id=m.org_id,
            org_name=m.organization.name,
            org_slug=m.organization.slug,
            role=m.role,
            is_default=m.is_default,
        )
        for m in memberships
        if m.organization.is_active
    ]

    # For platform admins with no org_id in token, return partial profile
    active_org_id = UUID(org_id_str) if org_id_str else None
    role_in_org: Optional[UR] = None
    if active_org_id:
        matching = [m for m in memberships if m.org_id == active_org_id]
        role_in_org = matching[0].role if matching else UR.SUPER_ADMIN

    return UserWithOrgResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        phone=user.phone,
        is_active=user.is_active,
        avatar_url=user.avatar_url,
        is_platform_admin=user.is_platform_admin,
        created_at=user.created_at,
        active_org_id=active_org_id,
        role_in_org=role_in_org,
        organizations=org_briefs,
    )


@router.post(
    "/forgot-password",
    response_model=ForgotPasswordResponse,
    status_code=status.HTTP_200_OK,
)
async def forgot_password(
    payload: ForgotPasswordRequest,
    db: AsyncSession = Depends(get_db),
):
    """Request a password reset link. Always returns success to prevent user enumeration."""
    return await auth_service.request_password_reset(
        email=payload.email,
        db=db,
    )


@router.post(
    "/reset-password",
    response_model=ForgotPasswordResponse,
    status_code=status.HTTP_200_OK,
)
async def reset_password(
    payload: ResetPasswordRequest,
    db: AsyncSession = Depends(get_db),
):
    """Reset password using a valid reset token."""
    return await auth_service.reset_password(
        token=payload.token,
        new_password=payload.new_password,
        db=db,
    )


@router.get(
    "/invite-info", response_model=InviteInfoResponse, status_code=status.HTTP_200_OK
)
async def get_invite_info(
    token: str,
    db: AsyncSession = Depends(get_db),
):
    """Return info about an invitation (org name, role, etc.) for the accept-invite page."""
    return await org_service.get_invite_info(token=token, db=db)


@router.post(
    "/accept-invite",
    response_model=AcceptInviteResponse,
    status_code=status.HTTP_200_OK,
)
async def accept_invite(
    payload: AcceptInviteRequest,
    db: AsyncSession = Depends(get_db),
):
    """Accept an invitation. Creates user if needed, adds org membership, returns tokens."""
    return await org_service.accept_invite(
        token=payload.token,
        full_name=payload.full_name,
        password=payload.password,
        db=db,
    )
