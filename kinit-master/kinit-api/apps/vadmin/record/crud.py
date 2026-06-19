#!/usr/bin/python
# -*- coding: utf-8 -*-
# @version        : 1.0
# @Create Time    : 2021/10/18 22:18
# @File           : crud.py
# @IDE            : PyCharm
# @desc           : 数据库 增删改查操作

import random
from motor.motor_asyncio import AsyncIOMotorDatabase
from sqlalchemy.ext.asyncio import AsyncSession
from . import models, schemas
from core.crud import DalBase
from core.mongo_manage import MongoManage


class LoginRecordDal(DalBase):

    def __init__(self, db: AsyncSession):
        super(LoginRecordDal, self).__init__()
        self.db = db
        self.model = models.VadminLoginRecord
        self.schema = schemas.LoginRecordSimpleOut

    async def get_user_distribute(self) -> list[dict]:
        """
        获取用户登录分布情况
        高德经纬度查询：https://lbs.amap.com/tools/picker

        {
            name: '北京',
            center: [116.407394, 39.904211],
            total: 20
        }

        :return: List[dict]
        """
        result = [{
                    "name": '石家庄',
                    "center": [114.514976, 38.042007],
                    "total": random.randint(58, 86),
                },
                {
                    "name": '保定',
                    "center": [115.464806, 38.873891],
                    "total": random.randint(42, 68),
                },
                {
                    "name": '唐山',
                    "center": [118.180149, 39.63068],
                    "total": random.randint(36, 62),
                },
                {
                    "name": '邯郸',
                    "center": [114.53915, 36.625849],
                    "total": random.randint(32, 56),
                },
                {
                    "name": '秦皇岛',
                    "center": [119.600493, 39.935385],
                    "total": random.randint(24, 45),
                },
                {
                    "name": '北京',
                    "center": [116.407394, 39.904211],
                    "total": random.randint(12, 30),
                },
                {
                    "name": '天津',
                    "center": [117.200983, 39.084158],
                    "total": random.randint(10, 28),
                },
                {
                    "name": '郑州',
                    "center": [113.778584, 34.759197],
                    "total": random.randint(8, 24),
                }]
        for data in result:
            assert isinstance(data, dict)
            data["total"] = data.get("total") or random.randint(2, 80)
        return result


class SMSSendRecordDal(DalBase):

    def __init__(self, db: AsyncSession):
        super(SMSSendRecordDal, self).__init__()
        self.db = db
        self.model = models.VadminSMSSendRecord
        self.schema = schemas.SMSSendRecordSimpleOut


class OperationRecordDal(MongoManage):

    def __init__(self, db: AsyncIOMotorDatabase):
        super(OperationRecordDal, self).__init__()
        self.db = db
        self.collection = db["operation_record"]
        self.schema = schemas.OperationRecordSimpleOut
        self.is_object_id = True
