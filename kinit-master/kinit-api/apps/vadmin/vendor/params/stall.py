# -*- coding: utf-8 -*-

from fastapi import Depends

from core.dependencies import Paging, QueryParams


class StallParams(QueryParams):
    def __init__(
            self,
            params: Paging = Depends(),
            name: str = None,
            owner_name: str = None,
            category: str = None,
            status: str = None,
    ):
        super().__init__(params)
        self.v_order = "desc"
        self.v_order_field = "create_datetime"
        self.name = ("like", name)
        self.owner_name = ("like", owner_name)
        self.category = category
        self.status = status

