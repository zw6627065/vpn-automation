#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
macOS 语音触发：选择最快 Clash 代理并发起浏览器搜索（在线识别）
说明：请先复制 scripts/config.example.json -> scripts/config.json 并填写 Clash 本地 API 与 proxy_group
      请先复制 scripts/nodes.example.json -> scripts/nodes.json 并填写代理在 Clash 中的名称（proxy_name）和用于测速的 host
依赖：pip install -r requirements.txt
"""

import json
import subprocess
import webbrowser
import urllib.parse
import time
import platform
import os
import sys
import re

try:
    import speech_recognition as sr
    import requests
except Exception as e:
    print("缺少依赖，请先运行: python3 -m pip install -r requirements.txt")
    raise

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(HERE, "config.json")
NODES_PATH = os.path.join(HERE, "nodes.json")

# Helper: load json (prefer local config in scripts/)
def load_json(path, default=None):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return default

config = load_json(CONFIG_PATH, {})
nodes = load_json(NODES_PATH, [])

CLASH_API = config.get("clash_api", "http://127.0.0.1:9090")
PROXY_GROUP = config.get("proxy_group", "Proxy")
TOKEN = config.get("token", "")
LISTEN_TIMEOUT = config.get("listen_timeout", 5)
PHRASE_TIME_LIMIT = config.get("phrase_time_limit", 6)

HEADERS = {}
if TOKEN:
    HEADERS["Authorization"] = f"Bearer {TOKEN}"


def ping_host(host, count=2, timeout=1):
    """Ping host and try to extract avg latency on macOS/Linux. Return float('inf') on failure."""
    system = platform.system().lower()
    if system == "windows":
        cmd = ["ping", "-n", str(count), "-w", str(timeout*1000), host]
    else:
        cmd = ["ping", "-c", str(count), "-W", str(timeout), host]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=8)
        out = res.stdout
        # try to match rtt min/avg/max/mdev = x/x/x/x
        m = re.search(r"= [\d\.]+/([\d\.]+)", out)
        if m:
            return float(m.group(1))
    except Exception:
        pass
    return float("inf")


def choose_fastest(nodes_list):
    best = None
    best_lat = float('inf')
    for n in nodes_list:
        host = n.get("host")
        if not host:
            print(f"节点 {n.get('name')} 没有 host，跳过测速")
            continue
        lat = ping_host(host)
        print(f"{n.get('name')}({n.get('proxy_name')}) -> {lat} ms")
        if lat < best_lat:
            best_lat = lat
            best = n
    return best


def set_clash_proxy(proxy_name, group=PROXY_GROUP):
    """Set proxy for group via Clash API. Return True if success."""
    url = f"{CLASH_API}/proxies/{group}"
    payload = {"name": proxy_name}
    try:
        r = requests.put(url, json=payload, headers=HEADERS, timeout=5)
        if 200 <= r.status_code < 300:
            print(f"已设置 {group} -> {proxy_name}")
            return True
        else:
            print(f"切换失败: status={r.status_code}, body={r.text}")
    except Exception as e:
        print("切换请求异常:", e)
    return False


def listen_command():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("请说命令（示例：“连接 VPN” 或 “搜索 天气”）...")
        audio = r.listen(source, timeout=LISTEN_TIMEOUT, phrase_time_limit=PHRASE_TIME_LIMIT)
    try:
        text = r.recognize_google(audio, language="zh-CN")
        print("识别到：", text)
        return text.strip()
    except Exception as e:
        print("识别失败：", e)
        return ""


def handle_command(text):
    if not text:
        return
    low = text.lower()
    # VPN 相关关键词
    if "vpn" in low or "连接 vpn" in low or "连接代理" in low or "切换 代理" in low or "打开 vpn" in low:
        if not nodes:
            print("未配置节点。请复制 scripts/nodes.example.json 为 scripts/nodes.json 并填写代理名与 host。")
            return
        best = choose_fastest(nodes)
        if not best:
            print("未找到可用节点")
            return
        proxy_name = best.get("proxy_name")
        if not proxy_name:
            print("节点未配置 proxy_name，无法切换代理")
            return
        ok = set_clash_proxy(proxy_name)
        if not ok:
            print("尝试直接通过 Clash API 设置代理失败，请检查 Clash 是否运行且 API 可访问")
        return

    # 搜索
    if low.startswith("搜索") or "搜索" in low:
        q = low.replace("搜索", "").strip()
        if not q:
            print("未识别到搜索关键词")
            return
        url = "https://www.google.com/search?q=" + urllib.parse.quote(q)
        print(f"打开浏览器搜索: {q}")
        webbrowser.open(url)
        return

    print("未识别命令：", text)


if __name__ == '__main__':
    print("Voice VPN Automation (macOS) - starting")
    cmd = listen_command()
    handle_command(cmd)
