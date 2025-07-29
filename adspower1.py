#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
每日刷新 AdsPower 环境 Cookie
--------------------------------------------------
• 逐个启动指定的环境
• （可选）访问你想刷新的站点，让会话 Cookie 更新
• 读取浏览器中的最新 Cookie
• 通过 /user/update 写回环境，同时本地落盘一份备份
--------------------------------------------------
把脚本放到：   /opt/adspower/scripts/refresh_cookie.py  (示例)
"""

import os, sys, json, time, logging
from datetime import datetime
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

# ======== 配置区域 ========
# AdsPower Local API 地址（与客户端里 local_api 文件一致）
BASE = "http://127.0.0.1:27132"
# 需要刷新的环境 ID（填你自己的）
USER_IDS = ["kwnr7ym"]
# Cookie 备份目录
BACKUP_DIR = "./adspower/cookies"
# 访问哪个网址来触发 Cookie 更新（为空则不跳转）
TARGET_URL = "https://chatgpt.com"
# 等待页面加载秒数
WAIT_SECS = 8
# ======== END CONFIG ========

logging.basicConfig(
    filename="./adspower/log/adspower_cookie.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

def refresh_one(user_id: str):
    """启动 → 刷新 → 保存 Cookie → 关闭"""
    start = f"{BASE}/api/v1/browser/start?user_id={user_id}&open_tabs=1&ip_tab=0"
    resp = requests.get(start, timeout=30).json()
    if resp.get("code") != 0:
        logging.error("Start %s failed: %s", user_id, resp.get("msg"))
        return

    dbg_addr = resp["data"]["ws"]["selenium"]
    driver_path = resp["data"]["webdriver"]
    opts = Options()
    opts.add_experimental_option("debuggerAddress", dbg_addr)
    drv = webdriver.Chrome(service=Service(driver_path), options=opts)

    try:
        if TARGET_URL:
            drv.get(TARGET_URL)
        time.sleep(WAIT_SECS)

        cookies = drv.get_cookies()      # list[dict]
        cookie_json = json.dumps(cookies, ensure_ascii=False)

        # 写回环境
        upd_url = f"{BASE}/api/v1/user/update"
        payload = {"user_id": user_id, "cookie": cookie_json}
        upd = requests.post(upd_url, json=payload, timeout=30).json()
        if upd.get("code") != 0:
            logging.error("Update %s cookie failed: %s", user_id, upd.get("msg"))
        else:
            logging.info("Environment %s cookie updated ✔", user_id)

        # 本地备份
        os.makedirs(BACKUP_DIR, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d%H%M%S")
        with open(f"{BACKUP_DIR}/{user_id}_{ts}.json", "w", encoding="utf-8") as f:
            f.write(cookie_json)

    finally:
        drv.quit()
        requests.get(f"{BASE}/api/v1/browser/stop?user_id={user_id}", timeout=10)

def main():
    for uid in USER_IDS:
        refresh_one(uid)
        # 全局限流：接口 ≤1 req/s
        time.sleep(1)

if __name__ == "__main__":
    main()
