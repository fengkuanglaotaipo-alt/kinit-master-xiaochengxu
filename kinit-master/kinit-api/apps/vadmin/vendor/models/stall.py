# -*- coding: utf-8 -*-

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db.db_base import BaseModel


class VendorStall(BaseModel):
    __tablename__ = "vendor_stall"
    __table_args__ = ({"comment": "Vendor stall"})

    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True, comment="Stall name")
    owner_name: Mapped[str] = mapped_column(String(50), nullable=False, index=True, comment="Owner name")
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True, comment="Phone")
    address: Mapped[str] = mapped_column(String(255), nullable=False, comment="Address")
    category: Mapped[str] = mapped_column(String(50), nullable=False, index=True, comment="Business category")
    status: Mapped[str] = mapped_column(String(20), default="active", index=True, comment="active/inactive")

    feedbacks: Mapped[list["VendorFeedback"]] = relationship(back_populates="stall")

