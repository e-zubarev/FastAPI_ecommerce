from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from .products import Product


class OrderItem(BaseModel):
    """
    Схема товара в заказе
    """
    id: Annotated[
        int,
        Field(description='Уникальный идентификатор позиции заказа')
    ]
    product_id: Annotated[
        int,
        Field(description='Уникальный идентификатор товара')
    ]
    quantity: Annotated[
        int,
        Field(
            ge=1,
            description='Количество товара'
        )
    ]
    unit_price: Annotated[
        Decimal,
        Field(
            ge=0,
            description='Цена за единицу на момент покупки'
        )
    ]
    total_price: Annotated[
        Decimal,
        Field(
            ge=0,
            description='Итоговая сумма по позиции'
        )
    ]
    product: Annotated[
        Product | None,
        Field(
            default=None,
            description='Полная информация о товаре'
        )
    ]

    model_config = ConfigDict(from_attributes=True)


class Order(BaseModel):
    """
    Схема заказа
    """
    id: Annotated[
        int,
        Field(description='Уникальный идентификатор заказа')
    ]
    user_id: Annotated[
        int,
        Field(description='Уникальный идентификатор пользователя')
    ]
    status: Annotated[
        str,
        Field(description='Текущий статус заказа')
    ]
    total_amount: Annotated[
        Decimal,
        Field(
            ge=0,
            description='Общая стоимость заказа'
        )
    ]
    created_at: Annotated[
        datetime,
        Field(description='Дата и время создания заказа')
    ]
    updated_at: Annotated[
        datetime | None,
        Field(description='Дата и время обновления заказа')
    ]
    items: Annotated[
        list[OrderItem],
        Field(
            default_factory=list,
            description='Список позиций заказа'
        )
    ]

    model_config = ConfigDict(from_attributes=True)


class OrderList(BaseModel):
    """
    Схема списка заказов текущего пользователя с поддержкой пагинации
    """
    items: Annotated[
        list[Order],
        Field(description='Заказы на текущей странице')
    ]
    total: Annotated[
        int,
        Field(
            ge=0,
            description='Общее количество заказов'
        )
    ]
    page: Annotated[
        int,
        Field(
            ge=1,
            description='Номер текущей страницы'
        )
    ]
    page_size: Annotated[
        int,
        Field(
            ge=1,
            description='Количество элементов на странице'
        )
    ]
