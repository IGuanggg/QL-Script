# QL-Script · 青龙脚本工作台

> 一个自用的青龙面板脚本库。放着日常真正在跑的那些签到、任务、抽奖脚本。
>
> 不是「大而全」的脚本市场，是**能跑起来、跑完知道结果、坏了能查**的那一类。

```
┌──────────────────────────────────────────────────────────┐
│  32 个 JS  ·  7 个 Python  ·  15 份专题文档              │
│  零依赖优先  ·  多账号并发  ·  状态机去重  ·  推送可选     │
└──────────────────────────────────────────────────────────┘
```

**快速跳转** — [跑起来](#跑起来) · [脚本地图](#脚本地图) · [变量速查](#变量速查) · [踩过的坑](#踩过的坑) · [更新记录](#更新记录)

<details>
<summary><b>⚠️ 使用前请读这三行</b></summary>

<br>

1. 只对你**自己有权操作**的账号使用。
2. 所有 Cookie / Token 只存在你自己的青龙里，这个仓库不收集任何东西。
3. 平台改接口是常态。脚本失效不代表写错了，先看[踩过的坑](#踩过的坑)里的排查顺序。

</details>

---

## 跑起来

三步，不废话。

**① 拉库**

青龙面板 → 订阅管理 → 新建订阅，填：

```
https://github.com/IGuanggg/QL-Script.git
```

分支 `main`，定时随意（建议 `0 12 * * *`），白名单留空。

> 想让脚本文件不跟仓库里的废文件混在一起，白名单填 `\.(js|py)$`。

**② 装依赖**

大部分脚本零依赖，直接跑。只有这几个需要装东西：

| 脚本 | 需要什么 | 一条命令 |
| :--- | :--- | :--- |
| `ks_duck_signin.js` | Playwright + Chromium | `npx playwright install chromium --with-deps` |
| `longhu_signin.js` | cv2 + numpy（滑块求解） | `apk add --no-cache py3-opencv py3-numpy py3-requests py3-pillow` |
| `chinaUnicom.py` | 联通任务 | `pip3 install requests cryptography pillow` |
| `opple_daily.py` | `requests` | `pip3 install requests` |
| `cap_solver.py` | 验证码识别核心 | `pip3 install onnxruntime numpy opencv-python` |

容器里省空间可以只装系统 chromium：

```bash
apt install -y chromium fonts-wqy-zenhei
export CHROME_PATH=/usr/bin/chromium
```

**③ 填变量 + 建任务**

环境变量在面板「环境变量」里加，多账号用 `&` 或换行分隔。任务命令统一是：

```bash
task 脚本名.js      # 或
python3 脚本名.py
```

定时不用自己想，每个脚本文件头的注释里都写了建议值，复制过来就行。

---

## 脚本地图

按「你每天想拿什么」来找，比按字母排更实用。

### 💰 钱和积分

| 脚本 | 拿什么 | 需要的变量 |
| :--- | :--- | :--- |
| `unicom_signin.js` | 联通话费红包、签到积分 | `chinaUnicomCookie` |
| `chinaUnicom.py` | 联通任务 + 验证码自动识别 | `chinaUnicomCookie` |
| `sf_qinglong.js` | 顺丰速运积分、快递券 | `SfsyUrl` |
| `kugou_concept_daily.js` | 酷狗概念版金币 → 现金 | `KG_CK` |
| `kugou_withdraw.js` | 酷狗提现窗口巡检 | `KG_CK` `KG_OPENID` |
| `hellobike_welfare.js` | 哈啰骑行积分、奖励金 | `HELLOBIKE_CK` |
| `rainyun_signin.js` | 雨云签到 +500 积分 | `RAINYUN_*` |

### 🛍️ 商城与会员

| 脚本 | 拿什么 | 需要的变量 |
| :--- | :--- | :--- |
| `oppo_store_daily.js` | OPPO 商城积分、抽奖 | `oppo_ck` |
| `miniso_signin.js` | 名创优品 mini 币 | `MINISO_ACCOUNT` |
| `longhu_signin.js` | 龙湖珑珠成长值 | `longhu_token` |
| `lvdi_zunxiang_signin.js` | 绿地尊享积分 | `LVDI_*` |
| `maimen_signin.js` | 麦当劳领券 + 抽奖 | `MAIMEN_MCP_TOKEN` |
| `xiaotiane_daily.js` | 小天鹅鹅仔养成 | `XTN_*` |
| `opple_daily.py` | 欧普照明积分 | `OPPLE_TOKEN` |
| `keep.js` | Keep 奖牌 | `KEEP_*` |

### 🍜 食品饮料

`yili_daily.js` · `mswefls.js` · `htmwg.js` · `jdfls.js` · `qchyjlb.js` · `rqtyg.js` · `yybpc.js` · `yshyjlb.js` · `mpcbh.js` · `hqcsh.js` · `fsinstax.js` · `zippo.js` · `gjjj.js`

这一批结构几乎一样：微信小程序 Cookie → 签到 → 抽奖。变量名形如 `XXX_CK` / `XXX_PUSH`，具体看各自文件头。

### 📱 短视频

| 脚本 | 能干什么 | 干不了什么 |
| :--- | :--- | :--- |
| `ks_nebula_daily.js` | 签到、开宝箱、任务卡、任务上报 | 看广告 / 刷视频 / 直播（App 内行为） |
| `ks_duck_signin.js` | 招财鸭签到 / 喂食 / 领奖 / 饲料雨 | 搜索任务（需 App 深链） |
| `ks_catch_duck.js` | 抓鸭子 init→report | ⚠️ 需 `__NS_sig3`，当前跑不通 |
| `ks_ios_watch.js` | 调网关让真机 App 自己上滑 | 需越狱设备 + Frida |

> 快手这四个的能力边界写得很实在，别指望纯 HTTP 能全自动。详见 [README-快手极速版.md](README-快手极速版.md)。

### 🎁 电商活动

| 脚本 | 说明 |
| :--- | :--- |
| `shangou_daily.js` | 淘宝闪购抽免单 + 幸运星 |
| `sgqx_v2.js` / `shangou_qx_ck.js` | QX 取 CK 工具（非青龙脚本） |
| `diag.js` / `diag2.js` | 淘宝闪购诊断探针 |

### 🧰 公共件与工具

| 文件 | 作用 |
| :--- | :--- |
| `sendNotify.js` | 统一推送通道，被各脚本 `require` |
| `grab_longhu_token.js` | 龙湖取 Token 工具 |
| `oppo_ck_panel.js` / `oppo_login.js` | OPPO 取 CK 面板 |
| `cap_solver.py` | 联通验证码 ONNX 识别核心 |
| `_align.js` / `_lock.js` | 酷狗整点对齐 + 单实例锁 |
| `caiyun_ad.js` | 彩云天气去广告（Quantumult X 重写，不是青龙脚本） |

### 📄 专题文档

十五份，讲到变量级：

```
README-中国联通签到.md      README-快手极速版.md
README-OPPO商城签到.md      README-OPPO取CK工具.md
README-淘宝闪购签到.md      README-淘宝闪购QX取CK.md
README-酷狗概念版签到.md    README-哈啰签到.md
README-伊利签到.md          README-龙湖天街签到.md
README-绿地尊享签到.md      README-欧普照明签到.md
README-雨云签到.md          README-麦门认证机签到.md
```

---

## 变量速查

只列必填的。可选变量（超时、推送、并发数）在各脚本文件头注释里。

### 运营商

```bash
# 联通（两套脚本共用一份 Cookie）
chinaUnicomCookie = "..."          # 完整 Cookie 串

# 电信
CT_PHONE    = "13800000000"
CT_PASSWORD = "..."                # 服务密码
```

### 商城 / 会员

```bash
oppo_ck          = "..."           # 只需 TOKENSID，其他埋点字段都不用带
MINISO_ACCOUNT   = "..."           # 手机号#密码 或 Cookie
longhu_token     = "..."
longhu_dx        = "..."           # 指纹模块用
OPPLE_TOKEN      = "..."
MAIMEN_MCP_TOKEN = "..."
```

### 出行 / 生活

```bash
SfsyUrl        = "..."             # 顺丰签到链接（整条 URL）
HELLOBIKE_CK   = "..."             # 哈啰小程序 Cookie
HELLOBIKE_CITY = "310000"          # 城市码，任务按城市下发
HELLOBIKE_LON  = "121.473701"
HELLOBIKE_LAT  = "31.230416"
```

### 短视频

```bash
ks_ck       = "备注#完整Cookie"     # 多账号换行；必须含 egid 才能调写接口
ks_mode     = "light"              # light 跳过 56 个任务点击上报，省风控分
ks_box_wait = "off"                # ⚠️ 别开 on，有死循环风险
ks_delay    = "8-25"               # 多账号间隔
```

### 电商活动

```bash
SHANGOU_CK     = "..."             # 淘宝闪购 Cookie
SHANGOU_UMT    = "..."             # ⚠️ 必填，否则领奖判 RISK_USER
SHANGOU_UTDID  = "..."
SHANGOU_ELE_UA = "..."
SHANGOU_P2P    = "off"             # 建议关掉，默认开着会送助力
```

### 推送（可选，跟所有脚本共用）

任选一个配就行：

```bash
QYWX_KEY        = "..."            # 企业微信机器人
PUSH_PLUS_TOKEN = "..."            # PushPlus
BARK_PUSH       = "..."            # Bark
TG_BOT_TOKEN    = "..."            # Telegram
TG_CHAT_ID      = "..."
```

---

## 踩过的坑

这一节是这仓库最有用的部分。都是真踩过的，不是抄的。

### 排错先看这个顺序

```
① 看日志尾部有没有 "Completed" / "Failed"
     ↓ 有 Failed
② 看最后 10 行的报错类型
     ↓ ModuleNotFoundError
③ 缺依赖（cv2 / numpy / playwright…）→ 补装，别当成账号问题
     ↓ ReferenceError / SyntaxError
④ 是脚本本身坏了（比如注释吞掉定义）→ 拉最新版
     ↓ 「风控」/ 滑块求解失败
⑤ 先查依赖装没装（假风控最常见），再怀疑账号
     ↓ result=50 / 10023 / 签名失败
⑥ 是接口要签名了 → 该接口纯 HTTP 做不了，别硬试
     ↓ 未登录 / 10023
⑦ 是 Cookie 过期了 → 重抓
```

### 几个具体的

<details>
<summary><b>JS 编译能过，跑起来却 ReferenceError</b></summary>

<br>

**典型**：`oppo_store_daily.js` 报 `ENV_SIGN_ACT is not defined`

**原因**：文件头部大块注释里写了 `/api/xxx/** 全部是...`，那个 `**` 后面的 `/` 被 JS 当成注释结束符 `*/`。块注释不嵌套，于是后面几百行全被吞进注释。

**识别**：`node --check` 能过（语法合法），只有运行时才炸。

**修**：拉最新版，或者手工在头部注释结尾补一行 `*/`。

</details>

<details>
<summary><b>龙湖报「风控」，但账号其实没事</b></summary>

<br>

**表现**：日志里 3 个号，1、2 号 `🛡️ 需要人机验证，本轮解滑块未成功`，3 号 `💤 今日已签到`。

看到 2 个号被拦、1 个号正常，很容易以为前两个号被拉黑了。**实际上多半是依赖没装。**

**判据**：同一个号**当天手动在 App 签过**就能正常显示「已签到」——服务端没封号，只是脚本解不出滑块。

**真因**：求解器要 `cv2`，青龙 Alpine 镜像不自带。pypi 没有 musl wheel，pip 会退源码编译，容器没 ninja/make → 装不上 → 求解器导入即崩 → 脚本把「解不出」当成「被风控」。

**修**：青龙新建一次性任务，命令填：

```bash
apk add --no-cache py3-opencv py3-numpy py3-requests py3-pillow
```

装完必读一条：`apk add py3-opencv` 装到 **python3.14** 的目录，而青龙主 `python3` 是 **3.11**，两边 site-packages 不同。锁定解释器：

```bash
longhu_python = /usr/bin/python3
```

**验证**：

```bash
/usr/bin/python3 lhbili/solve_once.py 测试
```

出现 `success=True` + `CAPTCHA_TOKEN=...` 就是通的；`NONE` 就是没通。

> 详细排查表见 [README-龙湖天街签到.md](README-龙湖天街签到.md)。

</details>

<details>
<summary><b>快手所有接口回 10023</b></summary>

<br>

**原因**：`kpn` 字段不对。网页版 Cookie 带的是 `KUAISHOU_VISION`，nebula 接口不认。

**对照表**：

| kpn 值 | 结果 |
| :--- | :--- |
| 不带 kpn | ✅ |
| `KUAISHOU_NEBULA` | ✅ |
| `NEBULA` | ✅ |
| `KUAISHOU_VISION` | ❌ 10023 |
| `KUAISHOU` | ❌ 10023 |

**修**：`ks_nebula_daily.js` 的 `KsClient` 构造里已自动纠偏，直接用。

</details>

<details>
<summary><b>快手接口回 result=50</b></summary>

<br>

`50` = `__NS_sig3` 签名验证失败。这个接口**必须**带 App 侧签名，纯 HTTP 复现不了。

已知需要签名、别浪费时间的接口：

```
/rest/n/nebula/daily/report
/rest/n/nebula/encourage/push4coin/reward
/rest/wd/encourage/unionTask/treasureBox/additionalReward
/rest/wd/usergrowth/encourage/matrix/resource/action
```

`ks_nebula_daily.js` 里内嵌了一个 23KB 的签名沙箱（从官方 chunk 原样抠的），能出 56 位签名，但服务端只认 App 原生的 68 位。所以**网页侧签名一定是 50**，别指望。

</details>

<details>
<summary><b>淘宝闪购领奖全部 RISK_USER</b></summary>

<br>

**原因**：缺 `x-umt`（真机令牌）。

**修**：抓包拿三个头，全填上：

```bash
SHANGOU_UMT    = "..."
SHANGOU_UTDID  = "..."
SHANGOU_ELE_UA = "..."
```

少一个都可能被判风险。

</details>

<details>
<summary><b>哈啰脚本签到成功但积分不涨</b></summary>

<br>

**原因**：城市码不对。任务按城市下发，`HELLOBIKE_CITY` 跟实际常驻地不一致，签到能过但任务列表是空的。

**修**：

```bash
HELLOBIKE_CITY = "310000"    # 上海；北京 110000，广州 440100
HELLOBIKE_LON  = "121.473701"
HELLOBIKE_LAT  = "31.230416"
```

坐标和城市码要配套。

</details>

<details>
<summary><b>联通脚本一直卡在验证码</b></summary>

<br>

**原因**：`cap_solver.py` 依赖没装全。

**修**：

```bash
pip3 install onnxruntime numpy opencv-python pillow
```

装完还是识别失败，说明模型对新验证码失效了，等更新。

</details>

<details>
<summary><b>推送一条都没收到</b></summary>

<br>

排查顺序：

1. 变量名拼对了吗（`PUSH_PLUS_TOKEN` 不是 `PUSHPLUS_TOKEN`）
2. 脚本里 `ks_push` / `oppo_push` 这类开关是不是 `off`
3. 全局 `TYpush=off` 会屏蔽所有脚本推送
4. 青龙「通知设置」里对应的渠道配了吗

</details>

---

## 更新记录

倒序，只记有影响的。

| 日期 | 内容 |
| :--- | :--- |
| **2026-12-10** | 🔧 `oppo_store_daily.js` 补回头部块注释闭合符 —— 之前 `marketing/**` 误触发 `*/`，把 13 个 `ENV_` 常量全吞进注释，运行时 `ENV_SIGN_ACT is not defined`<br>📄 README 重排 |
| **2026-12-09** | 🚀 `hellobike_welfare.js` 同步上游：UA 改五段可配置（`HELLOBIKE_UA_*`），新增 `--preview` / `--check` / `--dry` 开关，抵扣通道观看数可调 |
| **2026-12-02** | 🛒 淘宝闪购握手接口改业务接口，拿用户级 `_m_h5_tk`（原匿名接口只给游客令牌，调签到必叠风控） |
| **2026-12-01** | 🎬 快手四条线首发：主站金币、招财鸭、抓鸭子、看视频 |
| **2026-11-22** | 🦆 招财鸭全自动（Playwright 跑真实页面点击） |
| **2026-11-15** | 🚴 哈啰福利中心首发 |
| **2026-11-01** | 🛍️ OPPO 商城首发 |

---

## 目录结构

```
QL-Script/
├── *.js                      32 个青龙脚本（Node 18+）
├── *.py                      7 个 Python 脚本（3.8+）
├── README-*.md               15 份专题文档
├── sendNotify.js             推送模块
├── scripts/
│   └── apply-custom.js       上游同步后的定制回填（助力码等）
├── Notice.json               远程通知配置
└── *.qx.*                    Quantumult X 规则（非青龙）
```

---

## 写在最后

这套脚本的定位很简单：**自己每天在跑，顺手放上来**。

所以有些地方会显得「不够工程化」——没有 CI、没有单元测试、没有版本号规范。但每个脚本的文件头都尽量写清楚了接口、返回码、能做什么、不能做什么。看代码比看文档快的时候，直接看代码注释。

接口失效是常态。失效了先看[踩过的坑](#踩过的坑)，那个排查顺序能省不少时间。

**免责** — 仅供个人学习与技术研究。使用可能导致账号受限、积分清零，后果自负。别拿去批量注册、代签到、售卖。
