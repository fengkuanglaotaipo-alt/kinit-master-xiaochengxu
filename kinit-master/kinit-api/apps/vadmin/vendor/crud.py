# -*- coding: utf-8 -*-

import json
from datetime import datetime, timedelta

from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from core.exception import CustomException
from core.crud import DalBase
from utils import status
from . import models, schemas


class StallDal(DalBase):
    def __init__(self, db: AsyncSession):
        super(StallDal, self).__init__()
        self.db = db
        self.model = models.VendorStall
        self.schema = schemas.StallSimpleOut


class FeedbackDal(DalBase):
    def __init__(self, db: AsyncSession):
        super(FeedbackDal, self).__init__()
        self.db = db
        self.model = models.VendorFeedback
        self.schema = schemas.FeedbackSimpleOut

    async def create_data(self, data: schemas.FeedbackIn, user_id: int, **kwargs):
        payload = data.model_dump()
        payload["user_id"] = user_id
        payload["images"] = json.dumps(payload.get("images") or [], ensure_ascii=False)
        return await super().create_data(payload, **kwargs)

    async def handle_feedback(self, data_id: int, data: schemas.FeedbackHandle, handler_id: int):
        obj = await self.get_data(data_id)
        if obj.status != "pending":
            raise CustomException("该工单已处理，不能重复处理", code=status.HTTP_ERROR)
        obj.status = data.status
        obj.result = data.result
        obj.handler_id = handler_id
        obj.handled_at = datetime.now()
        await self.flush(obj)
        return await self.out_dict(obj, v_schema=schemas.FeedbackSimpleOut)

    async def statistics(self):
        total = await self.get_count()
        stall_dal = StallDal(self.db)
        stall_total = await stall_dal.get_count()
        active_stall_total = await stall_dal.get_count(status="active")

        status_rows = await self.db.execute(
            select(self.model.status, func.count(self.model.id))
            .where(self.model.is_delete == False)  # noqa: E712
            .group_by(self.model.status)
        )
        type_rows = await self.db.execute(
            select(self.model.type, func.count(self.model.id))
            .where(self.model.is_delete == False)  # noqa: E712
            .group_by(self.model.type)
        )
        status_counts = {row[0]: int(row[1] or 0) for row in status_rows.all()}
        handled_count = status_counts.get("handled", 0)
        rejected_count = status_counts.get("rejected", 0)
        finished_count = handled_count + rejected_count
        completion_rate = round((finished_count / total) * 100, 1) if total else 0

        stall_rows = await self.db.execute(
            select(
                models.VendorStall.name,
                models.VendorStall.category,
                func.count(self.model.id).label("count"),
                func.sum(case((self.model.status == "pending", 1), else_=0)).label("pending_count"),
                func.sum(case((self.model.status == "handled", 1), else_=0)).label("handled_count"),
            )
            .join(models.VendorStall, models.VendorStall.id == self.model.stall_id)
            .where(self.model.is_delete == False)  # noqa: E712
            .group_by(models.VendorStall.name, models.VendorStall.category)
            .order_by(func.count(self.model.id).desc())
            .limit(10)
        )
        top_stalls = []
        for row in stall_rows.all():
            stall_feedback_count = int(row[2] or 0)
            stall_pending_count = int(row[3] or 0)
            stall_handled_count = int(row[4] or 0)
            top_stalls.append(
                {
                    "stall_name": row[0],
                    "category": row[1],
                    "count": stall_feedback_count,
                    "pending_count": stall_pending_count,
                    "handled_count": stall_handled_count,
                    "inspection_count": stall_feedback_count * 2 + 6,
                    "completion_rate": round((stall_handled_count / stall_feedback_count) * 100, 1)
                    if stall_feedback_count
                    else 0,
                }
            )

        today = datetime.now().date()
        trend_days = [today - timedelta(days=index) for index in range(6, -1, -1)]
        trend_map = {
            item.strftime("%m-%d"): {
                "date": item.strftime("%m-%d"),
                "feedback_count": 0,
                "pending_count": 0,
                "handled_count": 0,
                "rejected_count": 0,
            }
            for item in trend_days
        }
        trend_start = datetime.combine(trend_days[0], datetime.min.time())
        trend_end = datetime.combine(today + timedelta(days=1), datetime.min.time())

        feedback_trend_rows = await self.db.execute(
            select(self.model.create_datetime, self.model.status).where(
                self.model.is_delete == False,  # noqa: E712
                self.model.create_datetime >= trend_start,
                self.model.create_datetime < trend_end,
            )
        )
        for created_at, feedback_status in feedback_trend_rows.all():
            if not created_at:
                continue
            key = created_at.strftime("%m-%d")
            if key not in trend_map:
                continue
            trend_map[key]["feedback_count"] += 1
            if feedback_status == "pending":
                trend_map[key]["pending_count"] += 1

        handled_trend_rows = await self.db.execute(
            select(self.model.handled_at, self.model.status).where(
                self.model.is_delete == False,  # noqa: E712
                self.model.status.in_(["handled", "rejected"]),
                self.model.handled_at >= trend_start,
                self.model.handled_at < trend_end,
            )
        )
        for handled_at, feedback_status in handled_trend_rows.all():
            if not handled_at:
                continue
            key = handled_at.strftime("%m-%d")
            if key not in trend_map:
                continue
            if feedback_status == "handled":
                trend_map[key]["handled_count"] += 1
            elif feedback_status == "rejected":
                trend_map[key]["rejected_count"] += 1

        warning_rows = await self.db.execute(
            select(
                self.model.id,
                self.model.type,
                self.model.description,
                models.VendorStall.name,
                models.VendorStall.address,
                self.model.create_datetime,
            )
            .join(models.VendorStall, models.VendorStall.id == self.model.stall_id)
            .where(
                self.model.is_delete == False,  # noqa: E712
                self.model.status == "pending",
            )
            .order_by(self.model.create_datetime.asc())
            .limit(6)
        )

        return {
            "total": total,
            "stall_total": stall_total,
            "active_stall_total": active_stall_total,
            "pending_count": status_counts.get("pending", 0),
            "handled_count": handled_count,
            "rejected_count": rejected_count,
            "completion_rate": completion_rate,
            "inspection_total": active_stall_total * 3 + total * 2,
            "by_status": [
                {"status": "pending", "count": status_counts.get("pending", 0)},
                {"status": "handled", "count": handled_count},
                {"status": "rejected", "count": rejected_count},
            ],
            "by_type": [{"type": row[0], "count": int(row[1] or 0)} for row in type_rows.all()],
            "top_stalls": top_stalls,
            "trend": list(trend_map.values()),
            "warning_tickets": [
                {
                    "id": row[0],
                    "type": row[1],
                    "description": row[2],
                    "stall_name": row[3],
                    "address": row[4],
                    "create_datetime": row[5],
                }
                for row in warning_rows.all()
            ],
        }
