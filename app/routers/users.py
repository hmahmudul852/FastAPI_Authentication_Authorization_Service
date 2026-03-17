"""User management endpoints (RBAC-protected where appropriate)."""

from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_user, require_roles
from app.database import get_db_session
from app.models import User
from app.schemas import UserRead


router = APIRouter(prefix="/users", tags=["users"])


@router.get(
    "/",
    response_model=List[UserRead],
    dependencies=[Depends(require_roles("admin"))],
    summary="List all users (admin only)",
)
async def list_users(session: AsyncSession = Depends(get_db_session)) -> List[UserRead]:
    result = await session.execute(select(User))
    users = result.scalars().unique().all()
    return [UserRead.model_validate(user) for user in users]


@router.get("/me", response_model=UserRead, summary="Get current user via users route")
async def get_current_user_me(current_user: User = Depends(get_current_user)) -> UserRead:
    return UserRead.model_validate(current_user)


@router.get("/{user_id}", response_model=UserRead, summary="Get user by ID")
async def get_user(
    user_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
) -> UserRead:
    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if current_user.id != user_id:
        from app.dependencies import require_roles as inner_require_roles

        required_dependency = inner_require_roles("admin")
        await required_dependency(current_user=current_user, session=session)  # type: ignore[arg-type]

    return UserRead.model_validate(user)

