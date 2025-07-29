import json

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
import time

def selenium_example():
    # 如果你使用 webdriver_manager 自动管理 ChromeDriver，可这样写
    from webdriver_manager.chrome import ChromeDriverManager
    service = Service(ChromeDriverManager().install())

    # 也可设为 headless 模式，不显示浏览器界面
    options = webdriver.ChromeOptions()
    # options.add_argument('--headless')

    driver = webdriver.Chrome(service=service, options=options)

    # 如果需要提前设置 Cookies（比如你已经有了登陆后的一些 token）
    # 先打开某个域名，再把 Cookie 加进去
    driver.get("https://app-global.adspower.net")
    time.sleep(2)  # 等待网页加载

    json_text = r"""
        [
    {
        "domain": ".adspower.net",
        "expirationDate": 1777517872.482291,
        "hostOnly": false,
        "httpOnly": true,
        "name": "mix_auth_token",
        "path": "/",
        "sameSite": "no_restriction",
        "secure": true,
        "session": false,
        "storeId": null,
        "value": "9d68479f6bd4b4030b303159d415196cc8bc9ecfbfbee008a76da61b35bebc81a%3A2%3A%7Bi%3A0%3Bs%3A14%3A%22mix_auth_token%22%3Bi%3A1%3Bs%3A112%3A%22eyJpZCI6IjYyNzc4MTMiLCJjb21wYW55X2lkIjoiNTI1OTM2NCIsInRva2VuIjoiMzBiOGJkNzk2MDQxOWMxMjA0ODNhNmZiMDQxMTU3ODkifQ%3D%3D%22%3B%7D"
    },
    {
        "domain": ".adspower.net",
        "expirationDate": 1774061874.463465,
        "hostOnly": false,
        "httpOnly": true,
        "name": "mix_sys_token",
        "path": "/",
        "sameSite": "no_restriction",
        "secure": true,
        "session": false,
        "storeId": null,
        "value": "0110bf0db9f5d567802ce2145c75847202fe46ae6cf41dde302cb472ed71332ca%3A2%3A%7Bi%3A0%3Bs%3A13%3A%22mix_sys_token%22%3Bi%3A1%3Bs%3A592%3A%22eyJhIjoiMzFNQWRSbWp5QjBjL1Zwa2MzdHNKODhDTVFVVnNPbDhzOExRT1lrTHltdTRsSXM1U1JWbWxDam8zUUY4VG1iMTlnL00wczQ3UGJjMkhEdXBNaTRpWGhscG9GYmNTNDJSNHdxOVF0a2NuOGo2YWl2ZTA4RGYyQmo3WW1mMjRDTUNLQVkrUll0M3FYcjlkMzIyWndhSzdVWmVib1ExaUVDek9zaEJjTDE2bW9rPSIsImIiOiI1OFY5SGFtR2M2dURacG5va2E5c1RuZ1pxVDB3K1NUcHBBODZrM0J0SEZxSWhYNUdSdC9makUyRFJvVXRLaUdBNFNLb29WV1AwUkRZSnFNYStlMGcyMjB3UTJrNHI2MmsyVXg4TE9aM3M0dkRrZWR5cVJqeUtRT1NheTRINWljcFFOT2VTV2VUS2hha3kzdStMclVzNVRUUTFrRE9JZ1BpM1NrL0VyQWYrSHYza01OYUhlaUViTkpoeUl1UURPSk5MQ09jTzNsTHRwZWZQcWc2eXl2L3F3ellvZE0yaXlxVXN3UTlIck1UVGJZQzF0bWFWWjdNUkxFWVdaMUNBM01pIn0%3D%22%3B%7D"
    },
    {
        "domain": ".adspower.net",
        "expirationDate": 1777454400.063007,
        "hostOnly": false,
        "httpOnly": false,
        "name": "_ga_M3SH6JC3VD",
        "path": "/",
        "sameSite": null,
        "secure": false,
        "session": false,
        "storeId": null,
        "value": "GS1.1.1742894400.15.0.1742894400.60.0.0"
    },
    {
        "domain": ".adspower.net",
        "expirationDate": 1777517875.188948,
        "hostOnly": false,
        "httpOnly": false,
        "name": "_ga",
        "path": "/",
        "sameSite": null,
        "secure": false,
        "session": false,
        "storeId": null,
        "value": "GA1.1.19889546.1740887450"
    },
    {
        "domain": ".adspower.net",
        "expirationDate": 1777517912.902514,
        "hostOnly": false,
        "httpOnly": false,
        "name": "_ga_6Z1VRZVC3X",
        "path": "/",
        "sameSite": null,
        "secure": false,
        "session": false,
        "storeId": null,
        "value": "GS1.1.1742956631.3.1.1742957912.21.0.0"
    },
    {
        "domain": ".adspower.net",
        "expirationDate": 1774488993,
        "hostOnly": false,
        "httpOnly": false,
        "name": "_clck",
        "path": "/",
        "sameSite": null,
        "secure": false,
        "session": false,
        "storeId": null,
        "value": "pr0kqi%7C2%7Cfuj%7C0%7C1889"
    },
    {
        "domain": ".adspower.net",
        "expirationDate": 1774061873,
        "hostOnly": false,
        "httpOnly": false,
        "name": "__SYS_ID",
        "path": "/",
        "sameSite": null,
        "secure": false,
        "session": false,
        "storeId": null,
        "value": "2cc2699804d52404ee49a111542dfdf7"
    },
    {
        "domain": ".adspower.net",
        "expirationDate": 1743045356,
        "hostOnly": false,
        "httpOnly": false,
        "name": "_clsk",
        "path": "/",
        "sameSite": null,
        "secure": false,
        "session": false,
        "storeId": null,
        "value": "12aus1t%7C1742958956405%7C8%7C0%7Cw.clarity.ms%2Fcollect"
    },
    {
        "domain": ".adspower.net",
        "expirationDate": 1750733911,
        "hostOnly": false,
        "httpOnly": false,
        "name": "_fbp",
        "path": "/",
        "sameSite": "lax",
        "secure": false,
        "session": false,
        "storeId": null,
        "value": "fb.1.1742894415005.162485146466335180"
    },
    {
        "domain": ".adspower.net",
        "expirationDate": 1777454400.256745,
        "hostOnly": false,
        "httpOnly": false,
        "name": "_ga_GYSTDEWK7R",
        "path": "/",
        "sameSite": null,
        "secure": false,
        "session": false,
        "storeId": null,
        "value": "GS1.1.1742894400.15.0.1742894400.60.0.0"
    },
    {
        "domain": ".adspower.net",
        "expirationDate": 1748663447,
        "hostOnly": false,
        "httpOnly": false,
        "name": "_gcl_au",
        "path": "/",
        "sameSite": null,
        "secure": false,
        "session": false,
        "storeId": null,
        "value": "1.1.1883885866.1740887447"
    },
    {
        "domain": "app-global.adspower.net",
        "expirationDate": 1774493912,
        "hostOnly": true,
        "httpOnly": false,
        "name": "_ss_s_uid",
        "path": "/",
        "sameSite": null,
        "secure": false,
        "session": false,
        "storeId": null,
        "value": "912eef4cec2554542d674936cc01e13f"
    },
    {
        "domain": ".adspower.net",
        "expirationDate": 1774061872,
        "hostOnly": false,
        "httpOnly": false,
        "name": "LOCAL_KEY_IN_WEBSITE",
        "path": "/",
        "sameSite": null,
        "secure": false,
        "session": false,
        "storeId": null,
        "value": "0cf7d64502e6051bff32345833bce546"
    }
]
        """

    # 例如你有 cookies_list 跟之前类似：
    cookies_list = json.loads(json_text)
    for ck in cookies_list:
        # Selenium 的 cookie 格式略有不同，如需可以只保留 name, value, domain, path
        driver.add_cookie({
            "name": ck["name"],
            "value": ck["value"],
            "domain": ck["domain"],
            "path": ck["path"]
        })

    # 带上 Cookies 后，重新访问个人设置页面
    driver.get("https://app-global.adspower.net/personalSettings?type=single")
    time.sleep(3)

    # 此时浏览器将执行前端逻辑（如 AJAX）并渲染页面
    # 你就可以像人工操作那样定位元素、提取文本

    # 示例：查找「其他设备」列表
    # 先查找 class 包含 '_other_device_' 之类的容器，再到里面找具体 item
    # (仅示例，实际需要依据前端结构)
    try:
        device_block = driver.find_element(By.CSS_SELECTOR, "div._other_device_em8gz_156 div._scroll_wrapper_em8gz_82")
        info_wrappers = device_block.find_elements(By.CSS_SELECTOR, "div._info_wrapper_em8gz_87")

        devices = []
        for info in info_wrappers:
            # 分别定位设备名、ip、时间等
            name_elm = info.find_element(By.CSS_SELECTOR, 'div._top_info_em8gz_111 span')
            ip_elm   = info.find_element(By.CSS_SELECTOR, 'div._bottom_info_em8gz_116')
            time_elm = info.find_element(By.CSS_SELECTOR, 'span._date_em8gz_144')

            device_name = name_elm.text.strip()
            device_ip   = ip_elm.text.strip()
            last_time   = time_elm.text.strip()
            devices.append({
                "device_name": device_name,
                "device_ip": device_ip,
                "last_login": last_time
            })

        print("获取到的设备列表:", devices)
    except Exception as e:
        print("[!] 查找设备列表失败:", e)

    driver.quit()

if __name__ == "__main__":
    selenium_example()
