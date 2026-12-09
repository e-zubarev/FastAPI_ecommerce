from decimal import Decimal

from sqlalchemy import delete, func, insert, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy.orm.attributes import set_committed_value

from app import exceptions as exc
from app import models, schemas
from app.crud.carts import get_cart_items
from app.crud.products import decrease_stock
from app.crud.carts import delete_cart




async def get_order(
        db: AsyncSession,
        *,
        order_id: int
) -> models.Order | None:
    """
    Получить полную информацию о заказе по идентификатору
    """
    stmt = (
        select(models.Order)
        .options(
            selectinload(models.Order.items)
            .selectinload(models.OrderItem.product)
        )
        .where(models.Order.id == order_id)
    )

    return await db.scalar(stmt)


async def create_order(
        db: AsyncSession,
        *,
        user_id: int
) -> models.Order:
    """
    Создать заказ пользователя
    """
    stmt = (
        insert(models.Order)
        .values(user_id=user_id)
        .returning(models.Order)
    )

    return await db.scalar(stmt)


async def create_order_from_cart(
        db: AsyncSession,
        *,
        user_id: int
) -> models.Order:
    """
    Создать заказ на основе корзины пользователя.
    Вычесть остатки и очистить корзину
    """
    cart_items = await get_cart_items(db=db, user_id=user_id)
    if not cart_items:
        raise exc.DomainError(exc.CART_EMPTY)

    total_amount = Decimal('0')
    order_items = []

    for cart_item in cart_items:
        product = cart_item.product
        if not product.is_active:
            raise exc.DomainError(exc.PRODUCT_UNAVAILABLE, product_name=product.name)

        unit_price = await decrease_stock(db=db, product_id=product.id, quantity=cart_item.quantity)
        if unit_price is None:
            raise exc.DomainError(exc.INSUFFICIENT_STOCK, product_name=product.name)

        total_price = unit_price * cart_item.quantity
        total_amount += total_price

        order_items.append({
            'product_id': cart_item.product_id,
            'quantity': cart_item.quantity,
            'unit_price': unit_price,
            'total_price': total_price
        })

    order_stmt = (
        insert(models.Order)
        .values(
            user_id=user_id,
            total_amount=total_amount
        )
        .returning(models.Order)
    )
    order = await db.scalar(order_stmt)

    for item in order_items:
        item['order_id'] = order.id

    inserted_items = (
        await db.scalars(
            insert(models.OrderItem)
            .returning(models.OrderItem),
            order_items
        )
    ).all()

    products_by_id = {ci.product_id: ci.product for ci in cart_items}
    for item in inserted_items:
        set_committed_value(item, 'product', products_by_id.get(item.product_id))

    set_committed_value(order, 'items', list(inserted_items))

    await delete_cart(db=db, user_id=user_id)

    return order
