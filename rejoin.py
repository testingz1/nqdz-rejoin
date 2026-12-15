#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Nqdz Rejoin - launcher.
Kiểm tra key với server Nqdz Hub, key hợp lệ thì tải tool về và chạy trong bộ nhớ.
Mua key / xem key / reset HWID: bot Discord Nqdz Hub.
"""
import atexit
import hashlib
import json
import os
import shlex
import signal
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request

SERVER = "http://hcm3.vibehost.vn:20021"     # server của bot Nqdz Hub (VibeHost)
PRODUCT = "rejoin"
HERE = os.path.dirname(os.path.abspath(__file__))
KEY_FILE = os.path.join(HERE, "key.txt")
SESSION_FILE = os.path.join(HERE, ".session")
FATAL = {"invalid_key", "expired", "banned", "hwid_mismatch", "in_use"}
REASONS = {
    "invalid_key": "Key không đúng hoặc đã bị xoá.",
    "expired": "Key đã hết hạn. Gia hạn trong bot Nqdz Hub.",
    "banned": "Key đã bị khoá.",
    "hwid_mismatch": "Key đã gắn đủ số máy đã mua. Bấm Reset HWID trong bot Nqdz Hub, hoặc mua key nhiều máy hơn.",
    "in_use": "Key đang chạy đủ số máy đã mua. Tắt tool ở máy khác hoặc chờ khoảng 5 phút.",
    "missing_hwid": "Không đọc được thông tin máy.",
    "rate_limited": "Thử lại quá nhanh, chờ 1 phút.",
    "tool_unavailable": "Server chưa có bản tool, báo admin.",
}


def col(t, c):
    return {"r": "\033[1;31m", "g": "\033[1;32m", "y": "\033[1;33m", "c": "\033[1;36m"}[c] + t + "\033[0m"


def ensure_root():
    if os.geteuid() == 0:
        return
    keep = []
    for k in ("PATH", "LD_LIBRARY_PATH", "HOME", "PREFIX", "TMPDIR", "LANG", "TERM", "RJ_KEY"):
        if os.environ.get(k):
            keep.append(f"export {k}={shlex.quote(os.environ[k])};")
    keep.append(f"export RJ_OWNER_UID={os.getuid()};")
    inner = " ".join(keep) + " exec " + " ".join(
        shlex.quote(a) for a in [sys.executable, os.path.abspath(__file__)] + sys.argv[1:])
    os.execvp("su", ["su", "-c", inner])


def sh(cmd):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=15).stdout.strip()
    except Exception:
        return ""


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read().strip()
    except OSError:
        return ""


def hwid():
    """Ghép nhiều thông tin máy rồi băm. Đổi riêng Android ID không đủ để thành máy mới."""
    parts = [
        sh("settings get secure android_id"),
        sh("getprop ro.serialno") or sh("getprop ro.boot.serialno"),
        sh("getprop ro.build.fingerprint"),
        sh("getprop ro.product.model") + "/" + sh("getprop ro.product.board"),
        read("/sys/class/net/wlan0/address") or read("/sys/class/net/eth0/address"),
    ]
    raw = "|".join(parts)
    return hashlib.sha256(("nqdz-rejoin:" + raw).encode()).hexdigest()[:48]


def post(path, body):
    req = urllib.request.Request(
        f"{SERVER.rstrip('/')}/api/tool/{PRODUCT}/{path}", data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "nqdz-rejoin"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode())
        except ValueError:
            return {"ok": False, "reason": f"http_{e.code}"}
    except Exception as e:  # mạng lỗi / server đang ngủ
        return {"ok": False, "reason": "network", "detail": str(e)}


def save_owned(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    owner = os.environ.get("RJ_OWNER_UID")
    if owner:
        sh(f"chown {owner}:{owner} {shlex.quote(path)}")


def get_key(force_ask=False):
    key = "" if force_ask else (os.environ.get("RJ_KEY") or read(KEY_FILE))
    while not key:
        try:
            key = input(col("Nhập key Nqdz Rejoin: ", "g")).strip()
        except EOFError:
            sys.exit(1)
    save_owned(KEY_FILE, key)
    return key


def start():
    key = get_key()
    hw = hwid()
    auto = "--auto" in sys.argv
    while True:
        print(col("Đang kiểm tra key...", "c"))
        r = post("verify", {"key": key, "hwid": hw, "session": read(SESSION_FILE)})
        if r.get("ok"):
            break
        reason = r.get("reason", "?")
        msg = REASONS.get(reason, f"Lỗi: {reason} {r.get('detail', '')}")
        print(col(msg, "r"))
        if reason in ("network", "rate_limited") or reason.startswith("http_5") or (reason == "in_use" and auto):
            time.sleep(30 if reason != "in_use" else 60)
            continue
        if auto:
            sys.exit(2)
        if reason in ("invalid_key", "expired", "banned"):
            key = get_key(force_ask=True)
            continue
        sys.exit(2)

    session = r["session"]
    save_owned(SESSION_FILE, session)
    exp = r.get("expiresAt")
    print(col("Key hợp lệ" + (f", hết hạn {time.strftime('%d/%m/%Y %H:%M', time.localtime(exp / 1000))}" if exp else ""), "g"))
    files = r.get("files", {})
    for name, content in files.items():
        if name.endswith(".py"):
            continue
        save_owned(os.path.join(HERE, name), content)

    def release():
        post("release", {"key": key, "session": session})
    atexit.register(release)
    for sig in (signal.SIGTERM, signal.SIGHUP):
        try:
            signal.signal(sig, lambda *_: sys.exit(0))   # tắt Termux / kill: vẫn thả key
        except (ValueError, OSError):
            pass

    def beat():
        fails = 0
        while True:
            time.sleep(int(r.get("beatEvery", 120)))
            p = post("ping", {"key": key, "session": session})
            if p.get("ok"):
                fails = 0
                continue
            if p.get("reason") in FATAL:
                print("\n" + col("Dừng tool: " + REASONS.get(p["reason"], p["reason"]), "r"), flush=True)
                os._exit(3)
            fails += 1
    threading.Thread(target=beat, daemon=True).start()

    code = files.get("rejoin.py")
    if not code:
        print(col("Server không gửi code tool.", "r"))
        sys.exit(2)
    g = {"__name__": "__main__", "__file__": os.path.abspath(__file__), "__builtins__": __builtins__}
    exec(compile(code, "nqdz_rejoin", "exec"), g)


if __name__ == "__main__":
    ensure_root()
    start()
