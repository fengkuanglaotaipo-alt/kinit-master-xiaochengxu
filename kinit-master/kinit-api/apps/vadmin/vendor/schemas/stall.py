# -*- coding: utf-8 -*-

from pydantic import BaseModel, ConfigDict

from core.data_types import DatetimeStr


class StallBase(BaseModel):
    name: str | None = None
    owner_name: str | None = None
    phone: str | None = None
    address: str | None = None
    category: str | None = None
    status: str | None = "active"


class StallIn(StallBase):
    name: str
    owner_name: str
    address: str
    category: str


class StallUpdate(StallBase):
    pass


class StallSimpleOut(StallBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    create_datetime: DatetimeStr
    update_datetime: DatetimeStr

