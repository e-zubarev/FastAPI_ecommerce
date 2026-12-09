from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud
from app import models, schemas
from app.auth import get_current_user
from app.db_depends import get_async_db
from app.exceptions import DomainError

router = APIRouter(prefix='/orders', tags=['orders'])


@router.post('/checkout', response_model=schemas.Order, status_code=status.HTTP_201_CREATED)
async def checkout_order(
        user: models.User = Depends(get_current_user),
        db: AsyncSession = Depends(get_async_db)
):
    """
    Создать заказ на основе текущей корзины пользователя.
    Сохраняет позиции заказа, вычитает остатки и очищает корзину
    """
    try:
        order = await crud.create_order_from_cart(db=db, user_id=user.id)
    except DomainError as error:
        await db.rollback()
        raise error.http_exception

    await db.commit()
    return order
