# -*- coding: utf-8 -*-

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from apps.vadmin.auth.models import VadminUser
from db.db_base import BaseModel


class VendorFeedback(BaseModel):
    __tablename__ = "vendor_feedback"
    __table_args__ = ({"comment": "Vendor feedback ticket"})

    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("vadmin_auth_user.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
        comment="Feedback user",
    )
    stall_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("vendor_stall.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
        comment="Vendor stall",
    )
    type: Mapped[str] = mapped_column(String(30), nullable=False, index=True, comment="Feedback type")
    description: Mapped[str] = mapped_column(Text, nullable=False, comment="Description")
    images: Mapped[str | None] = mapped_column(Text, nullable=True, comment="Image URL JSON")
    status: Mapped[str] = mapped_column(String(30), default="pending", index=True, comment="Ticket status")
    result: Mapped[str | None] = mapped_column(Text, nullable=True, comment="Handle result")
    handler_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("vadmin_auth_user.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
        comment="Handler",
    )
    handled_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="Handled at")

    user: Mapped[VadminUser] = relationship(foreign_keys=user_id)
    handler: Mapped[VadminUser | None] = relationship(foreign_keys=handler_id)
    stall: Mapped["VendorStall"] = relationship(foreign_keys=stall_id, back_populates="feedbacks")

