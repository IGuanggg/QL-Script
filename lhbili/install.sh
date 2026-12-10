#!/bin/sh
# ============================================================================
#  龙湖天街 · 滑块求解器依赖安装
# ============================================================================
#  背景：
#    longhu_signin.js 遇到 8040012 / 8040016（要求人机验证）时会调用
#    lhbili/solve_once.py 解滑块。求解器依赖 cv2 + numpy，缺一个就解不出来，
#    脚本会把结果误报为「风控」。
#
#  为什么不能用 pip：
#    青龙默认镜像是 Alpine（musl libc）。opencv-python-headless 在 PyPI 上
#    只发 manylinux / musllinux wheel，musllinux 那档长期空缺，pip 会退回
#    源码编译，而容器里没有 ninja/make → 构建必失败。
#    所以只能走 apk 的系统包 py3-opencv。
#
#  为什么必须指定 python3.14：
#    apk 的 py3-opencv 装到 /usr/lib/python3.14/site-packages。
#    青龙主 python 是 /usr/local/bin/python3（3.11），看不到这份 cv2。
#    /usr/bin/python3 是 3.14，能直接 import cv2。
#    longhu_signin.js 的 findPython() 优先取 /usr/bin/python3，
#    但仍建议显式设 longhu_python=/usr/bin/python3 锁定，避免以后 PATH 变化。
#
#  用法：
#    sh lhbili/install.sh          # 自动装缺的
#    sh lhbili/install.sh --check  # 只检查不安装
#
#  ⚠️ 青龙任务里不要写成 `sh lhbili/install.sh`。
#     青龙的 task 包装会把绝对路径改写成 `./install.sh`，报 can't open。
#     青龙里请直接建一次性任务，命令填：
#       apk add --no-cache py3-opencv py3-numpy py3-requests py3-pillow
#     本脚本适合在容器终端里手动用。
# ============================================================================

set -u

CHECK_ONLY=0
[ "${1:-}" = "--check" ] && CHECK_ONLY=1

# 优先用 3.14，退回 3.11
PY=""
for c in /usr/bin/python3 /usr/local/bin/python3 python3; do
    if command -v "$c" >/dev/null 2>&1; then
        PY="$c"
        break
    fi
done

if [ -z "$PY" ]; then
    echo "✗ 找不到 python3"
    exit 1
fi

echo "解释器: $PY"
"$PY" -V 2>&1 | sed 's/^/  /'

missing=""
for m in cv2 numpy requests PIL; do
    if "$PY" -c "import $m" >/dev/null 2>&1; then
        printf '  ✓ %-10s %s\n' "$m" "$("$PY" -c "import $m;print(getattr($m,'__version__','?'))" 2>/dev/null)"
    else
        printf '  ✗ %-10s 缺失\n' "$m"
        missing="$missing $m"
    fi
done

if [ -z "$missing" ]; then
    echo ""
    echo "✓ 依赖齐全，可以直接跑 longhu_signin.js"
    exit 0
fi

if [ "$CHECK_ONLY" = "1" ]; then
    echo ""
    echo "缺少:$missing"
    echo "执行 sh lhbili/install.sh 安装"
    exit 2
fi

# 只有 cv2 缺失才需要 apk（numpy 会作为依赖自动带上）
echo ""
echo "正在安装（约 100~300 MB，慢的话等几分钟）…"

if ! command -v apk >/dev/null 2>&1; then
    echo "✗ 当前不是 Alpine（没有 apk）。"
    echo "  Debian / Ubuntu 镜像请改用："
    echo "    pip3 install opencv-python-headless numpy requests pillow"
    exit 1
fi

# 清掉可能残留的锁（上次安装被中断会留下）
rm -f /lib/apk/db/lock 2>/dev/null

apk add --no-cache py3-opencv py3-numpy py3-requests py3-pillow

echo ""
echo "=== 复查 ==="
ok=1
for m in cv2 numpy requests PIL; do
    if "$PY" -c "import $m" >/dev/null 2>&1; then
        printf '  ✓ %-10s %s\n' "$m" "$("$PY" -c "import $m;print(getattr($m,'__version__','?'))" 2>/dev/null)"
    else
        printf '  ✗ %-10s 仍缺失\n' "$m"
        ok=0
    fi
done

echo ""
if [ "$ok" = "1" ]; then
    echo "✓ 安装完成。"
    echo ""
    echo "建议同时在青龙环境变量里加一条，锁死解释器："
    echo "  longhu_python = /usr/bin/python3"
    echo ""
    echo "验证："
    echo "  $PY lhbili/solve_once.py 测试"
    echo "  看到 CAPTCHA_TOKEN=xxxx（不是 NONE）就是通的"
    exit 0
fi

echo "✗ 仍有缺失。可能原因："
echo "  1. apk 源里没有对应包 → 检查 /etc/apk/repositories"
echo "  2. 磁盘满了 → df -h"
echo "  3. 之前安装中断留下锁 → rm -f /lib/apk/db/lock 后重试"
exit 1
