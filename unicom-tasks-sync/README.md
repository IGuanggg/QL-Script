# 联通日常任务（unicom-tasks）· 凭据与部署

> 第三方项目：[`xbwlgzs1/unicom-daily-tasks`](https://github.com/xbwlgzs1/unicom-daily-tasks)
> 内核 v1.2.1 · 11 个模块 · 图形版 + CLI
>
> 本文只讲**凭据怎么修**和**怎么和 `unicom_signin.js` 分工**，不讲项目本身。

---

## 一、它和 unicom_signin.js 什么关系

两套完全独立，各有各的账号库：

| | `unicom_signin.js` | `unicom-tasks` |
| :--- | :--- | :--- |
| 来源 | 本仓库 | 第三方 |
| 凭据 | 青龙变量 `unicom`（手机号:密码） | `/ql/data/unicom/accounts.json` |
| 登录方式 | 密码 + Playwright 过滑块 | token_online（短信登录换来的） |
| 模块 | 10 | **11**（多「通通乡村」） |
| 耗时 | ~300s | ~190s |
| 更新 | 订阅自动拉 | 手动替换 |
| 强项 | **签到区话费红包** | **通通乡村 / 沃云手机 / 云盘细项** |

实测两者互补得很好：

- `unicom_signin.js` 的签到区正常，能拿话费红包
- `unicom-tasks` 的签到区返回 `[notice]`（token 权限不同），但通通乡村、沃云手机、云盘全通

**分工建议**：

```
45 8 * * *   unicom_signin.js     签到区、话费红包、10 个扩展模块
30 8 * * *   unicom-tasks         通通乡村、沃云手机、云盘细项
```

错开 15 分钟，避免同时请求。

---

## 二、凭据格式：不是加密串

`accounts.json` 里每个账号长这样：

```json
{
  "id": "afec8d01d8f4c",
  "config": "bdb545529ca887...84d6#0f9af50ad791...a4fa420",
  "note": "联通 156****5036",
  "enabled": true,
  "last_time": "",
  "last_status": "",
  "last_balance": ""
}
```

`config` 里那段长长的十六进制**不是加密**，就是两个 token 拼的：

```
config = token_online + "#" + app_id
```

长度校验：`608 + 1 + 160 = 769`，和实测一致。

所以修凭据不需要反编译任何加密逻辑。

---

## 三、凭据从哪来

短信登录网页工具（`unicom_login_server.py`）产出的 `unicom_sms_creds.json`：

```json
{
  "token_online": "bdb545529ca887...",
  "app_id":       "0f9af50ad791...",
  "cookie":       "acw_tc=276082ac...",
  "mobile":       "15622715036",
  "captured_at":  "2026-12-11T00:20:39+08:00"
}
```

正好包含 `config` 需要的两段。

### 多久会过期

`token_online` 大概 **2~3 周**。实测：

```
2026-11-19 抓的 → 2026-12-11 失效（22 天）
```

过期表现：

```
[00:03:21] 账号[1]登录失败[1]: None
[00:03:23] 账号[1]🔄 登录重试 2/3
[00:03:23] 账号[1]登录失败[1]: None
[00:03:26] 账号[1]登录流程失败，跳过该账号
```

看到这个先查 `captured_at`，别急着怀疑账号。

---

## 四、怎么修

### ① 走一遍短信登录

浏览器打开你的登录工具（默认 `http://HOST:8787/`）：

手机号 → 发送验证码 → 拖滑块 → 收短信 → 点登录。

### ② 把凭证递进容器

这里有个关键点：**登录工具跑在宿主机，青龙跑在容器里，两边默认不通**。

容器内 `/ql/data` 挂的就是宿主 `/opt/qinglong/data`（`/proc/self/mountinfo` 可查）：

```
506 497 254:1 /opt/qinglong/data /ql/data rw,relatime
```

所以宿主机上一条命令即可：

```bash
cp /opt/unicom-login/unicom_sms_creds.json \
   /opt/qinglong/data/scripts/unicom-tasks/unicom_sms_creds.json
```

### ③ 写入 accounts.json

```bash
python3 sync_creds.py              # 写入（自动备份原文件）
python3 sync_creds.py --dry        # 只看会写什么
```

脚本会：

- 读 `unicom_sms_creds.json`，拼成 `token_online#app_id`
- 按**脱敏号**匹配 accounts.json 里的 `note`（`联通 156****5036`）
- 命中就替换 `config`，清掉 `last_time` / `last_status`
- 没命中就新建一条
- 落盘前备份成 `accounts.json.bak-YYYYmmdd-HHMMSS`

### ④ 验证

青龙里点「联通日常任务」运行，看到这两行就是通了：

```
[00:25:33] 账号[1]登录成功
[00:25:33] 账号[1]💾 [缓存保存] Token 已写入本地文件
```

---

## 五、长期做法：让登录直接生效（已实施）

不必每次 cp。让登录服务把凭证直接写到容器挂载点，登录完就自动同步。

### ① 代码支持 `UNICOM_CREDS_DIR`

`unicom_login_server.py` 的顶部原本是：

```python
BASE = os.path.dirname(os.path.abspath(__file__))
CREDS = os.path.join(BASE, "unicom_sms_creds.json")
READY_FLAG = os.path.join(BASE, "unicom_sms_ready.flag")
```

改成：

```python
BASE = os.path.dirname(os.path.abspath(__file__))
# 凭证输出目录：默认本目录；可用 UNICOM_CREDS_DIR 指向青龙挂载点
OUT_DIR = os.environ.get("UNICOM_CREDS_DIR") or BASE
CREDS = os.path.join(OUT_DIR, "unicom_sms_creds.json")
READY_FLAG = os.path.join(OUT_DIR, "unicom_sms_ready.flag")
```

**不设环境变量时行为完全不变**，所以是向后兼容的。

### ② systemd 里指过去

`/etc/systemd/system/unicom-login.service` 的 `[Service]` 段加一行：

```ini
Environment=UNICOM_CREDS_DIR=/opt/qinglong/data/scripts/unicom-tasks
```

然后：

```bash
systemctl daemon-reload && systemctl restart unicom-login
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8787/    # 应回 200
```

### ③ 登录成功后自动同步 accounts.json

在 `unicom_login_server.py` 写凭证的那段之后（`return {"status": "ok", ...}` 之前）插入：

```python
    # 顺手同步到 unicom-tasks 的 accounts.json（config = token_online#app_id）
    try:
        _sync = "/opt/qinglong/data/scripts/unicom-tasks-sync/sync_creds.py"
        if os.path.exists(_sync):
            import subprocess
            _r = subprocess.run(["python3", _sync], capture_output=True, timeout=30)
            print("   sync rc=" + str(_r.returncode))
    except Exception as _e:
        print("   sync exception: " + str(_e))
```

### 验证配置生效

```bash
cd /opt/unicom-login
UNICOM_CREDS_DIR=/opt/qinglong/data/scripts/unicom-tasks \
  python3 -c "import unicom_login_server as m; print(m.CREDS)"
# 期望输出 /opt/qinglong/data/scripts/unicom-tasks/unicom_sms_creds.json
```

### 之后你的维护动作

```
2~3 周一次：浏览器打开 8787 → 短信登录 → 完事
```

凭证落地、config 写入、备份，全自动。

---

## 五之补充：为什么不把 ecs_token 也给 unicom_signin.js

`unicom_sms_creds.json` 的 cookie 里确实有 `ecs_token`（`eyJ` 开头，464 字符），理论上能喂给 `unicom_signin.js` 的 token 模式：

```bash
unicom = 15622715036#eyJkYXRhIjoi...
```

但**不建议**，因为会丢掉自愈：

| 方案 | unicom_signin.js | token 过期后 |
| :--- | :--- | :--- |
| 密码模式（现用） | `15622715036:密码` | **自动过滑块重新登录** |
| token 模式 | `15622715036#eyJ...` | 需手动短信登录 |

保持密码模式 = 只有 `unicom-tasks` 一套需要人工维护，周期 2~3 周。

---

## 六、常见错误对照

| 日志 | 原因 | 处理 |
| :--- | :--- | :--- |
| `登录失败[1]: None` ×3 | `token_online` 过期 | 重新短信登录 + `sync_creds.py` |
| `config` 长度不是 769 | 拼接时少了 `#` 或字段没取到 | 检查 `unicom_sms_creds.json` 两个字段 |
| `matched: 0` | `note` 是脱敏号，用完整号比对不上 | 按 `156****5036` 格式匹配 |
| `签到区查询失败[notice]` | 短信 token 权限低于密码登录 | 正常现象，签到区交给 `unicom_signin.js` |
| `通通乡村: 地块N充能失败[-1]: 账户余额不足` | 碳能量不够，不是脚本问题 | 无视 |

---

## 七、这套独有的东西值得留吗

值得，但只有两个：

**① 通通乡村**——签到 +50g 碳能量 + 垃圾分类 + 地块充能（能量够才成功）

**② 沃云手机**——10 个任务 + 积分签到 + 抽奖。实测：

```
沃云手机: 签到：成功
沃云手机: 积分签到：签到成功！
沃云手机: 当前积分 495
```

后者 `unicom_signin.js` 里是 `沃云手机: 登录失败，跳过`，确实补上了。

其余模块（权益超市、联通阅读、天天领现金）两边都能做，重复的部分无收益。

---

## 八、本文不涉及

- 项目自身代码逻辑（`core/legacy.py` 取自第三方脚本库）
- GUI / exe 的使用
- 安全管家会改动联通侧真实配置（黑名单/通讯录），默认关闭，本文不建议开
