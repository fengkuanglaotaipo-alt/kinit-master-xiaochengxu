# -*- coding: utf-8 -*-

import json
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, field_serializer

from apps.vadmin.auth.schemas import UserSimpleOut
from core.data_types import DatetimeStr
from .stall import StallSimpleOut

FeedbackType = Literal["hygiene", "noise", "road", "food_safety", "other"]
FeedbackStatus = Literal["pending", "handled", "rejected"]
FeedbackHandleStatus = Literal["handled", "rejected"]


class FeedbackBase(BaseModel):
    stall_id: int | None = None
    type: FeedbackType | None = None
    description: str | None = None
    images: list[str] | str | None = None
    status: FeedbackStatus | None = "pending"
    result: str | None = None

    @field_serializer("images")
    def serialize_images(self, value: Any):
        if isinstance(value, str):
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return [value] if value else []
        return value or []


class FeedbackIn(FeedbackBase):
    stall_id: int
    type: FeedbackType
    description: str


class FeedbackUpdate(FeedbackBase):
    pass


class FeedbackHandle(BaseModel):
    status: FeedbackHandleStatus
    result: str | None = None


class FeedbackSimpleOut(FeedbackBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    handler_id: int | None = None
    handled_at: DatetimeStr | datetime | None = None
    create_datetime: DatetimeStr
    update_datetime: DatetimeStr


class FeedbackListOut(FeedbackSimpleOut):
    model_config = ConfigDict(from_attributes=True)

    user: UserSimpleOut
    handler: UserSimpleOut | None = None
    stall: StallSimpleOut


class FeedbackMineOut(FeedbackSimpleOut):
    model_config = ConfigDict(from_attributes=True)

    stall: StallSimpleOut
