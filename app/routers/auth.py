"""Authentication endpoints (register, login, refresh rotation, logout, me)."""

from datetime import datetime, timedelta
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db_session
from app.models import RefreshToken, Role, User
from app.schemas import LoginRequest, RegisterRequest, TokenResponse, UserRead
from app.security import create_access_token, create_refresh_token, hash_password, verify_password
from app.dependencies import get_current_user


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED, summary="Register a new user")
async def register_user(
    payload: RegisterRequest,
    session: AsyncSession = Depends(get_db_session),
) -> UserRead:
    existing = await session.execute(select(User).where(User.email == payload.email))
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    default_role = await session.execute(select(Role).where(Role.name == "user"))
    role = default_role.scalar_one_or_none()
    if role is None:
        role = Role(name="user", description="Default user role")
        session.add(role)
        await session.flush()

    user = User(
        email=payload.email,
        hashed_password=hash_password(payload.password),
        is_active=True,
    )
    user.roles.append(role)
    session.add(user)
    await session.commit()
    await session.refresh(user)

    return UserRead.model_validate(user)


@router.post("/login", response_model=TokenResponse, summary="Login and obtain access/refresh tokens")
async def login(
    payload: LoginRequest,
    response: Response,
    session: AsyncSession = Depends(get_db_session),
) -> TokenResponse:
    result = await session.execute(select(User).where(User.email == payload.email))
    user = result.scalar_one_or_none()
    if user is None or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    if not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    roles = [role.name for role in user.roles]
    access = create_access_token(str(user.id), roles)

    settings = get_settings()
    now = datetime.utcnow()
    refresh_expires_at = now + timedelta(days=settings.refresh_token_expire_days)
    jti = uuid4()

    refresh_token_row = RefreshToken(
        id=jti,
        user_id=user.id,
        issued_at=now,
        expires_at=refresh_expires_at,
        revoked=False,
    )
    session.add(refresh_token_row)
    await session.commit()

    refresh_jwt = create_refresh_token(str(user.id), str(jti), refresh_expires_at)

    response.set_cookie(
        key="refresh_token",
        value=refresh_jwt,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        max_age=int(settings.refresh_token_expire_days * 24 * 60 * 60),
        path="/auth",
    )

    return TokenResponse(access_token=access["token"], expires_in=int(settings.access_token_expire_minutes * 60))


@router.post("/refresh", response_model=TokenResponse, summary="Refresh access token using refresh cookie")
async def refresh_access_token(
    request: Request,
    response: Response,
    session: AsyncSession = Depends(get_db_session),
) -> TokenResponse:
    from app.security import decode_token

    settings = get_settings()
    raw_refresh = request.cookies.get("refresh_token")
    if not raw_refresh:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing refresh token")

    try:
        payload = decode_token(raw_refresh)
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

    if payload.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")

    jti = payload.get("jti")
    sub = payload.get("sub")
    if not jti or not sub:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token payload")

    now = datetime.utcnow()

    try:
        jti_uuid = UUID(str(jti))
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token id")

    result = await session.execute(select(RefreshToken).where(RefreshToken.id == jti_uuid))
    stored = result.scalar_one_or_none()
    if stored is None or stored.revoked or stored.expires_at <= now:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token expired or revoked")

    stored.revoked = True
    stored.revoked_at = now

    user_result = await session.execute(select(User).where(User.id == stored.user_id))
    user = user_result.scalar_one_or_none()
    if user is None or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found or inactive")

    roles = [role.name for role in user.roles]
    access = create_access_token(str(user.id), roles)

    new_expires_at = now + timedelta(days=settings.refresh_token_expire_days)
    new_jti = uuid4()

    new_refresh = RefreshToken(
        id=new_jti,
        user_id=user.id,
        issued_at=now,
        expires_at=new_expires_at,
        revoked=False,
    )
    session.add(new_refresh)
    await session.commit()

    new_refresh_jwt = create_refresh_token(str(user.id), str(new_jti), new_expires_at)
    response.set_cookie(
        key="refresh_token",
        value=new_refresh_jwt,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        max_age=int(settings.refresh_token_expire_days * 24 * 60 * 60),
        path="/auth",
    )

    return TokenResponse(access_token=access["token"], expires_in=int(settings.access_token_expire_minutes * 60))


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT, summary="Logout and revoke current refresh token")
async def logout(
    request: Request,
    response: Response,
    session: AsyncSession = Depends(get_db_session),
) -> None:
    raw_refresh = request.cookies.get("refresh_token")
    if raw_refresh:
        from app.security import decode_token

        try:
            payload = decode_token(raw_refresh)
            jti = payload.get("jti")
        except Exception:
            jti = None

        if jti:
            try:
                jti_uuid = UUID(str(jti))
            except Exception:
                jti_uuid = None

            if jti_uuid:
                result = await session.execute(select(RefreshToken).where(RefreshToken.id == jti_uuid))
                stored = result.scalar_one_or_none()
                if stored is not None and not stored.revoked:
                    stored.revoked = True
                    stored.revoked_at = datetime.utcnow()
                    await session.commit()

    response.delete_cookie(key="refresh_token", path="/auth")
    return None


@router.get("/me", response_model=UserRead, summary="Get current authenticated user")
async def read_me(current_user: User = Depends(get_current_user)) -> UserRead:  # type: ignore[name-defined]
    return UserRead.model_validate(current_user)

