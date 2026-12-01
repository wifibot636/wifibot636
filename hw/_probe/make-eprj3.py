# 手工生成一个最小 .eprj3 工程索引（不经过 EDA 客户端），验证「直接写文件」可行性
import json
import os
import uuid

root = r"E:\6_harness\car-edc\hw\_probe\handmade\handmade-mini"
os.makedirs(root, exist_ok=True)

owner = "3342acaddc9b4501858ca5ae6e9a36c7"  # 本机客户端用户 uuid（取自 car-edc-v1）
idx = {
    "name": "handmade-mini",
    "owner_uuid": owner,
    "creator_uuid": owner,
    "created_at": "2026-11-25 22:30:00",
    "updated_at": "2026-11-25 22:30:00",
    "modifier_uuid": owner,
    "content": "hand-written eprj3 index, no GUI involved",
    "archive": False,
    "cbb_project": 0,
    "thumb": "",
    "ticket": 1,
    "g_ticket": 1,
    "boards": [],
    "block_symbol_attrs_groups": {},
    "default_sheet": "",
    "branch_uuid": "",
    "pcb_count": 0,
    "format": "folder",
}
path = os.path.join(root, "handmade-mini.eprj3")
with open(path, "w", encoding="utf-8") as f:
    json.dump(idx, f, ensure_ascii=False, indent=2)
print("written:", path, os.path.getsize(path), "bytes")
print("uuid sample:", uuid.uuid4().hex)
