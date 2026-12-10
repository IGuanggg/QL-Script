# -*- coding: utf-8 -*-
"""notify 模块: 原脚本 `from notify import send` 依赖的推送实现.

放在程序根目录, 使核心模块的 `from notify import send` 能直接命中本文件.
配置读取 app.settings (界面上的「推送 Token」), 不需要手写 notify.py.

补充: 汇总内容是 HTML（给 PushPlus 的 template=html 用的），
而 Bark 只渲染纯文本/Markdown —— 直接把 HTML 丢过去就会露出
<h3 style=...> <td padding:5px> 这类标签。所以 Bark 分支先转 Markdown。
"""
import os


def html_to_md(html):
    """把汇总 HTML 转成 Markdown（表格转表格，标题转 ###，其余剥标签）。"""
    import html as _h
    import re

    s = str(html)

    def conv_table(m):
        tbl = m.group(0)
        rows = re.findall(r"<tr[^>]*>(.*?)</tr>", tbl, re.S | re.I)
        out = []
        for r in rows:
            cells = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S | re.I)
            cells = [_h.unescape(re.sub(r"<[^>]+>", "", c)).strip() or "—" for c in cells]
            if not cells:
                continue
            out.append("| " + " | ".join(cells) + " |")
            if len(out) == 1:
                out.append("|" + "|".join([" :--- "] * len(cells)) + "|")
        return "\n" + "\n".join(out) + "\n\n" if out else ""

    s = re.sub(r"<table[^>]*>.*?</table>", conv_table, s, flags=re.S | re.I)
    s = re.sub(
        r"<h([1-6])[^>]*>(.*?)</h\1>",
        lambda m: "\n" + "#" * int(m.group(1)) + " " + re.sub(r"<[^>]+>", "", m.group(2)).strip() + "\n",
        s, flags=re.S | re.I,
    )
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"</p>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = _h.unescape(s)
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def send(title, content):
    """发送通知; 返回 True=成功. 未配置 Token 时只落日志, 不外发."""
    title = str(title or "")
    content = str(content or "")
    try:
        from app import logstream as _ls
    except Exception:
        _ls = None

    token = ""
    topic = ""
    try:
        from app.settings import Settings
        s = Settings()
        token = s.pushplus_token
        topic = s.pushplus_topic
    except Exception:
        token = os.environ.get("PUSH_PLUS_TOKEN", "").strip()
        topic = os.environ.get("PUSH_PLUS_TOPIC", "").strip()

    # 优先走青龙已有的 Bark（BARK_PUSH），没有配置再回退到 PushPlus
    bark = os.environ.get("BARK_PUSH", "").strip()
    if bark:
        import requests
        url = bark if bark.startswith("http") else "https://api.day.app/" + bark
        # Bark 不认 HTML，先转 Markdown，否则手机上一堆 <td style="padding:5px">
        body_text = html_to_md(content) if "<" in content and ">" in content else content
        try:
            res = requests.post(
                url,
                json={
                    "title": title,
                    "body": body_text,
                    "group": os.environ.get("BARK_GROUP", "").strip() or "签到",
                },
                timeout=20,
            )
            if res.status_code == 200:
                _log(f"✅ Bark 推送成功 (内容长度 {len(body_text)})", "ok")
                return True
            _log(f"❌ Bark 推送失败: HTTP {res.status_code}", "error")
        except Exception as e:
            _log(f"❌ Bark 推送异常: {e}", "error")

    if not token:
        _log("⚠️ 未配置推送 Token, 跳过推送 (可在「设置」填写)", "warn")
        _log("──── 推送内容预览 ────", "sys")
        for line in content.splitlines():
            _log(line, "info")
        _log("──── 预览结束 ────", "sys")
        return False

    import requests

    body = {"token": token, "title": title, "content": content, "template": "html"}
    if topic:
        body["topic"] = topic
    try:
        res = requests.post("https://www.pushplus.plus/send", json=body, timeout=20)
        data = res.json()
        if str(data.get("code")) == "200":
            _log(f"✅ 推送成功 (内容长度 {len(content)})", "ok")
            return True
        _log(f"❌ 推送失败: {data}", "error")
    except Exception as e:
        _log(f"❌ 推送异常: {e}", "error")
    return False


def _log(msg, level=None):
    """有 LogBus 就进总线 (界面可见), 否则打到真实 stdout"""
    import sys

    try:
        from app import logstream

        bus = getattr(logstream, "_CURRENT_BUS", None)
        if bus is not None:
            bus.emit(msg, level)
            return
    except Exception:
        pass
    try:
        sys.stdout.write(str(msg) + "\n")
    except Exception:
        pass
