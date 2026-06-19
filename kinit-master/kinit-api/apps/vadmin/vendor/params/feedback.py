# -*- coding: utf-8 -*-

from fastapi import Depends

from core.dependencies import Paging, QueryParams


class FeedbackParams(QueryParams):
    def __init__(
            self,
            params: Paging = Depends(),
            stall_id: int = None,
            user_id: int = None,
            type: str = None,
            status: str = None,
            keyword: str = None,
    ):
        super().__init__(params)
        self.v_order = "desc"
        self.v_order_field = "create_datetime"
        self.stall_id = stall_id
        self.user_id = user_id
        self.type = type
        self.status = status
        self.description = ("like", keyword)

