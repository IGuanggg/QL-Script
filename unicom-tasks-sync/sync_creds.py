# -*- coding: utf-8 -*-
"""
把短信登录工具产出的凭证，同步成 unicom-tasks 能直接吃的 accounts.json

背景
----
unicom-tasks 的账号库里 config 字段不是加密串，就是两个字段拼起来的：

    config = token_online + "#" + app_id

而短信登录工具（unicom_login_server.py / 8787 页面）产出的
unicom_sms_creds.json 里正好有这两个字段，拼起来就是 config。

所以「修凭据」= 用一份新的 unicom_sms_creds.json 重新拼 config 写进去。
不需要 reverse 任何加密。

多久会过期
----------
token_online 大概 2~3 周。过期表现是「登录失败[1]: None」，重试 3 次全挂。
本次实测：11-19 抓的凭证，12-11 已失效。

用法
----
    python3 sync_creds.py                 # 默认路径，写入 accounts.json
    python3 sync_creds.py --dry           # 只看会写什么，不落盘
    python3 sync_creds.py --creds A --accounts B

宿主上把凭证递进容器
--------------------
容器内 /ql/data 就是宿主 /opt/qinglong/data（同一个目录，挂载表可查）：

    cp /opt/unicom-login/unicom_sms_creds.json \
       /opt/qinglong/data/scripts/unicom-tasks/unicom_sms_creds.json

长期做法：把 unicom_login_server.py 的输出路径直接指到
/opt/qinglong/data/scripts/unicom-tasks/ 下，以后登录即生效，不用每次 cp。
"""
import argparse
import json
import os
import shutil
import sys
import time

DEFAULT_CREDS = "/ql/data/scripts/unicom-tasks/unicom_sms_creds.json"
DEFAULT_ACCOUNTS = "/ql/data/unicom/accounts.json"

# 同一个目录在容器里叫 /ql/data、在宿主机叫 /opt/qinglong/data。
# 8787 登录服务跑在宿主机，青龙任务跑在容器，两个场景都要能用。
_HOST_DATA = "/opt/qinglong/data"
if not os.path.isdir("/ql/data") and os.path.isdir(_HOST_DATA):
    DEFAULT_CREDS = DEFAULT_CREDS.replace("/ql/data", _HOST_DATA, 1)
    DEFAULT_ACCOUNTS = DEFAULT_ACCOUNTS.replace("/ql/data", _HOST_DATA, 1)


def mask(phone):
    p = str(phone or "")
    return (p[:3] + "****" + p[-4:]) if len(p) >= 7 else p


def load_creds(path):
    if not os.path.exists(path):
        raise SystemExit("找不到凭证文件：%s\n先把 8787 登录后的文件复制过来。" % path)
    d = json.load(open(path, encoding="utf-8"))
    tok = str(d.get("token_online") or "").strip()
    app_id = str(d.get("app_id") or "").strip()
    if not tok or not app_id:
        raise SystemExit("凭证缺字段 token_online / app_id")
    return {
        "config": tok + "#" + app_id,
        "mobile": str(d.get("mobile") or ""),
        "captured_at": d.get("captured_at") or "",
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--creds", default=DEFAULT_CREDS)
    ap.add_argument("--accounts", default=DEFAULT_ACCOUNTS)
    ap.add_argument("--dry", action="store_true")
    args = ap.parse_args()

    c = load_creds(args.creds)
    print("凭证来源 : %s" % args.creds)
    print("  手机号 : %s" % mask(c["mobile"]))
    print("  抓取于 : %s" % (c["captured_at"] or "(未标注)"))
    print("  config : %d 字符（token_online#app_id）" % len(c["config"]))

    accounts = []
    if os.path.exists(args.accounts):
        accounts = json.load(open(args.accounts, encoding="utf-8"))
        if not isinstance(accounts, list):
            accounts = []

    # note 里存的是脱敏号（联通 156****5036），所以按脱敏串比对
    hit = 0
    for a in accounts:
        note = str(a.get("note") or "")
        if mask(c["mobile"]) and (mask(c["mobile"]) in note or c["mobile"] in note):
            old = len(str(a.get("config") or ""))
            a["config"] = c["config"]
            a["enabled"] = True
            a["last_time"] = ""
            a["last_status"] = ""
            hit += 1
            print("\n命中已有账号：%s  config %d → %d" % (note, old, len(c["config"])))

    if hit == 0:
        accounts.append({
            "id": "afec%08x" % (abs(hash(c["mobile"])) % 0xFFFFFFFF),
            "config": c["config"],
            "note": "联通 " + mask(c["mobile"]),
            "enabled": True,
            "last_time": "",
            "last_status": "",
            "last_balance": "",
        })
        print("\n账号库里没有这个号，已新建一条：联通 %s" % mask(c["mobile"]))

    if args.dry:
        print("\n--dry：未落盘")
        return 0

    if os.path.exists(args.accounts):
        bak = args.accounts + ".bak-" + time.strftime("%Y%m%d-%H%M%S")
        shutil.copyfile(args.accounts, bak)
        print("\n已备份 → %s" % bak)

    os.makedirs(os.path.dirname(args.accounts), exist_ok=True)
    with open(args.accounts, "w", encoding="utf-8") as f:
        json.dump(accounts, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print("已写入。下一步跑一次验证：")
    print("  青龙里点「联通日常任务」运行，看到「账号[1]登录成功」就是通了")
    return 0


if __name__ == "__main__":
    sys.exit(main())
