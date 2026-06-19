# -*- coding: utf-8 -*-

import json
import random
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, UploadFile
from sqlalchemy.orm import joinedload

from apps.vadmin.auth import crud as auth_crud
from apps.vadmin.auth.utils.current import AllUserAuth, FullAdminAuth
from apps.vadmin.auth.utils.validation.auth import Auth
from core.dependencies import IdList
from utils.file.file_manage import FileManage
from utils.response import SuccessResponse
from . import crud, models, params, schemas

app = APIRouter()


SEED_STALLS = [
    {"name": "中山路早点摊", "owner_name": "林强", "phone": "13800010001", "address": "中山路夜市 A12", "category": "早餐", "status": "active"},
    {"name": "老陈板面", "owner_name": "陈明", "phone": "13800010002", "address": "人民路便民点 08", "category": "面食", "status": "active"},
    {"name": "鲜果小站", "owner_name": "赵丽", "phone": "13800010003", "address": "社区广场 B03", "category": "水果", "status": "active"},
    {"name": "河畔烧烤", "owner_name": "王鹏", "phone": "13800010004", "address": "滨河美食街 21", "category": "烧烤", "status": "active"},
    {"name": "绿茶小吃", "owner_name": "刘芳", "phone": "13800010005", "address": "南校门便民点 05", "category": "小吃", "status": "active"},
    {"name": "鲜豆浆摊", "owner_name": "孙杰", "phone": "13800010006", "address": "地铁 C2 口", "category": "饮品", "status": "active"},
    {"name": "阿姨肠粉", "owner_name": "胡梅", "phone": "13800010007", "address": "新华巷 16", "category": "小吃", "status": "active"},
    {"name": "麻辣烫推车", "owner_name": "唐瑞", "phone": "13800010008", "address": "花园路 33", "category": "快餐", "status": "active"},
    {"name": "甜玉米摊", "owner_name": "马涛", "phone": "13800010009", "address": "体育中心北门 02", "category": "小吃", "status": "inactive"},
    {"name": "夜市水饺", "owner_name": "徐宁", "phone": "13800010010", "address": "西街夜市 18", "category": "水饺", "status": "active"},
]

BASE_SEED_USERS = [
    {"telephone": "15020240125", "password": "test", "name": "河北用户01", "nickname": "石家庄市民", "gender": "0"},
    {"telephone": "15020240126", "password": "test", "name": "河北用户02", "nickname": "保定市民", "gender": "1"},
    {"telephone": "15020240127", "password": "test", "name": "河北用户03", "nickname": "唐山市民", "gender": "0"},
    {"telephone": "15020240128", "password": "test", "name": "河北用户04", "nickname": "邯郸市民", "gender": "1"},
    {"telephone": "15020240129", "password": "test", "name": "河北用户05", "nickname": "秦皇岛市民", "gender": "0"},
    {"telephone": "15020240130", "password": "test", "name": "河北用户06", "nickname": "廊坊市民", "gender": "1"},
    {"telephone": "15020240131", "password": "test", "name": "河北用户07", "nickname": "沧州市民", "gender": "0"},
    {"telephone": "15020240132", "password": "test", "name": "河北用户08", "nickname": "衡水市民", "gender": "1"},
]

HEBEI_CITIES = [
    "石家庄",
    "保定",
    "唐山",
    "邯郸",
    "秦皇岛",
    "廊坊",
    "沧州",
    "衡水",
    "邢台",
    "张家口",
    "承德",
]

FEEDBACK_TYPES = ["hygiene", "noise", "road", "food_safety", "other"]
FEEDBACK_DESCRIPTIONS = {
    "hygiene": [
        "摊位附近地面油污较多，希望及时清理。",
        "食品加工区垃圾桶未加盖，影响周边环境。",
        "收摊后纸巾和竹签散落在人行道。",
        "操作台下方有积水，建议督促摊主整改。",
    ],
    "noise": [
        "夜间叫卖声音较大，影响居民休息。",
        "设备噪音持续时间较长，希望降低音量。",
        "晚间营业时音响循环播放促销内容。",
        "收摊装卸物品声音较大，建议规范作业时间。",
    ],
    "road": [
        "摊位外摆占用人行通道。",
        "高峰期影响车辆和行人通行。",
        "排队人员较多，占用了非机动车道。",
        "流动摊车停放位置靠近路口，存在安全隐患。",
    ],
    "food_safety": [
        "部分食材未覆盖保存。",
        "工作人员未按要求佩戴口罩。",
        "熟食和生食摆放距离较近。",
        "食品留样和进货票据公示不完整。",
    ],
    "other": [
        "希望加强该点位巡查。",
        "摊位周边需要补充垃圾桶。",
        "建议对该点位设置明显经营边界。",
        "希望增加便民摊位编号公示牌。",
    ],
}
FEEDBACK_RESULTS = {
    "handled": [
        "已通知摊主整改，并完成现场复查。",
        "已安排网格员跟进处理。",
        "已完成清理并纳入重点巡查。",
        "已联系属地执法队现场规范经营秩序。",
        "摊主已签收整改告知单，后续继续复查。",
    ],
    "rejected": [
        "现场核查后未发现相关问题。",
        "反馈信息不完整，已退回补充。",
        "该问题不属于本点位工单范围，已建议重新提交。",
    ],
}


def build_seed_users(target: int = 60) -> list[dict]:
    result = BASE_SEED_USERS.copy()
    for index in range(len(BASE_SEED_USERS) + 1, target + 1):
        city = HEBEI_CITIES[(index - 1) % len(HEBEI_CITIES)]
        result.append(
            {
                "telephone": f"1502024{index:04d}",
                "password": "test",
                "name": f"河北用户{index:02d}",
                "nickname": f"{city}市民{index:02d}",
                "gender": "0" if index % 2 else "1",
            }
        )
    return result


@app.post("/seed", summary="Create demo vendor data")
async def seed_vendor_data(auth: Auth = Depends(FullAdminAuth())):
    stall_dal = crud.StallDal(auth.db)
    user_dal = auth_crud.UserDal(auth.db)
    feedback_dal = crud.FeedbackDal(auth.db)

    stalls = []
    created_stalls = 0
    for item in SEED_STALLS:
        exists = await stall_dal.get_data(name=item["name"], v_return_none=True)
        if not exists:
            await stall_dal.create_data(item)
            created_stalls += 1
            exists = await stall_dal.get_data(name=item["name"], v_return_none=True)
        stalls.append(exists)

    users = []
    created_users = 0
    seed_users = build_seed_users(60)
    for item in seed_users:
        exists = await user_dal.get_data(telephone=item["telephone"], v_return_none=True)
        user = await user_dal.get_or_create_public_user(item["telephone"], item["password"])
        if not exists:
            created_users += 1
        user.name = item["name"]
        user.nickname = item["nickname"]
        user.gender = item["gender"]
        user.last_login = datetime.now() - timedelta(
            days=random.randint(0, 12),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59),
        )
        user.last_ip = f"192.168.10.{random.randint(10, 240)}"
        users.append(user)
    await auth.db.flush()

    target_feedbacks = 220
    existing_feedbacks = await feedback_dal.get_count()
    created_feedbacks = 0
    if stalls and users and existing_feedbacks < target_feedbacks:
        for _ in range(target_feedbacks - existing_feedbacks):
            feedback_type = random.choice(FEEDBACK_TYPES)
            feedback_status = random.choices(
                ["pending", "handled", "rejected"],
                weights=[4, 8, 2],
                k=1,
            )[0]
            create_time = datetime.now() - timedelta(
                days=random.randint(0, 89),
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59),
            )
            feedback = models.VendorFeedback(
                user_id=random.choice(users).id,
                stall_id=random.choice(stalls).id,
                type=feedback_type,
                description=random.choice(FEEDBACK_DESCRIPTIONS[feedback_type]),
                images=json.dumps([], ensure_ascii=False),
                status=feedback_status,
                create_datetime=create_time,
                update_datetime=create_time,
            )
            if feedback_status != "pending":
                handle_time = create_time + timedelta(days=random.randint(1, 5))
                feedback.handler_id = auth.user.id
                feedback.handled_at = handle_time
                feedback.result = random.choice(FEEDBACK_RESULTS[feedback_status])
                feedback.update_datetime = handle_time
            auth.db.add(feedback)
            created_feedbacks += 1
        await auth.db.flush()

    return SuccessResponse(
        {
            "created_stalls": created_stalls,
            "created_users": created_users,
            "created_feedbacks": created_feedbacks,
            "total_seed_stalls": len(SEED_STALLS),
            "total_seed_users": len(seed_users),
            "target_feedbacks": target_feedbacks,
        }
    )


@app.get("/stalls", summary="Get vendor stall list")
async def get_stalls(p: params.StallParams = Depends(), auth: Auth = Depends(AllUserAuth())):
    datas, count = await crud.StallDal(auth.db).get_datas(**p.dict(), v_return_count=True)
    return SuccessResponse(datas, count=count)


@app.post("/stalls", summary="Create vendor stall")
async def create_stall(data: schemas.StallIn, auth: Auth = Depends(FullAdminAuth())):
    return SuccessResponse(await crud.StallDal(auth.db).create_data(data))


@app.put("/stalls/{data_id}", summary="Update vendor stall")
async def update_stall(data_id: int, data: schemas.StallUpdate, auth: Auth = Depends(FullAdminAuth())):
    return SuccessResponse(await crud.StallDal(auth.db).put_data(data_id, data))


@app.delete("/stalls", summary="Delete vendor stalls")
async def delete_stalls(ids: IdList = Depends(), auth: Auth = Depends(FullAdminAuth())):
    await crud.StallDal(auth.db).delete_datas(ids.ids, v_soft=True)
    return SuccessResponse("delete success")


@app.get("/feedbacks", summary="Get all feedback tickets")
async def get_feedbacks(p: params.FeedbackParams = Depends(), auth: Auth = Depends(FullAdminAuth())):
    model = models.VendorFeedback
    options = [joinedload(model.user), joinedload(model.handler), joinedload(model.stall)]
    datas, count = await crud.FeedbackDal(auth.db).get_datas(
        **p.dict(),
        v_options=options,
        v_schema=schemas.FeedbackListOut,
        v_return_count=True,
    )
    return SuccessResponse(datas, count=count)


@app.get("/feedbacks/mine", summary="Get current user's feedback tickets")
async def get_my_feedbacks(p: params.FeedbackParams = Depends(), auth: Auth = Depends(AllUserAuth())):
    model = models.VendorFeedback
    query = p.dict()
    query["user_id"] = auth.user.id
    options = [joinedload(model.stall)]
    datas, count = await crud.FeedbackDal(auth.db).get_datas(
        **query,
        v_options=options,
        v_schema=schemas.FeedbackMineOut,
        v_return_count=True,
    )
    return SuccessResponse(datas, count=count)


@app.post("/feedbacks", summary="Create feedback ticket")
async def create_feedback(data: schemas.FeedbackIn, auth: Auth = Depends(AllUserAuth())):
    return SuccessResponse(await crud.FeedbackDal(auth.db).create_data(data, user_id=auth.user.id))


@app.post("/feedbacks/images", summary="Upload feedback image")
async def upload_feedback_image(file: UploadFile, auth: Auth = Depends(AllUserAuth())):
    result = await FileManage(file, "/vendor/feedback/").save_image_local()
    return SuccessResponse({"image_url": result["remote_path"]})


@app.put("/feedbacks/{data_id}/handle", summary="Handle feedback ticket")
async def handle_feedback(data_id: int, data: schemas.FeedbackHandle, auth: Auth = Depends(FullAdminAuth())):
    return SuccessResponse(await crud.FeedbackDal(auth.db).handle_feedback(data_id, data, auth.user.id))


@app.delete("/feedbacks", summary="Delete feedback tickets")
async def delete_feedbacks(ids: IdList = Depends(), auth: Auth = Depends(FullAdminAuth())):
    await crud.FeedbackDal(auth.db).delete_datas(ids.ids, v_soft=True)
    return SuccessResponse("delete success")


@app.get("/statistics", summary="Get feedback statistics")
async def get_statistics(auth: Auth = Depends(FullAdminAuth())):
    return SuccessResponse(await crud.FeedbackDal(auth.db).statistics())
