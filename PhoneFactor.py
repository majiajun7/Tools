import os
import time
import random
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from bs4 import BeautifulSoup
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 设置请求头
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36'
}

cookies = {
    'SUB': '_2A25Kcwb3DeRhGeNL61AZ8yrPyDSIHXVp8QY_rDV8PUNbmtANLWXFkW9NSOGzfydpSJkGFTv3TQN_ai3aHCgrjZji',  # 替换为真实cookie值
    'SUBP': '0033WrSXqPxfM725Ws9jqgMF55529P9D9WWv7B7Roph1TLJEaizUK6Kb5JpX5KzhUgL.Fo-fehzRe0B0e0n2dJLoIp7LxKML1KBLBKnLxKqL1hnLBoMfSK5E1heXe0eR'
}

# 基础URL
base_url = 'https://s.weibo.com/weibo'
query = '%E6%B5%B7%E5%BA%95%E6%8D%9E'  # 查询关键词，已编码

# 创建保存图片的目录
output_dir = 'weibo_images'
os.makedirs(output_dir, exist_ok=True)

# 创建 Session 并设置重试机制
session = requests.Session()
retry = Retry(
    total=5,  # 最多重试5次
    backoff_factor=0.5,  # 每次重试之间延迟时间
    status_forcelist=[500, 502, 503, 504]  # 仅在特定错误码时重试
)
adapter = HTTPAdapter(max_retries=retry)
session.mount('http://', adapter)
session.mount('https://', adapter)

# 遍历 1-50 页
for page in range(1, 51):
    print(f'正在处理第 {page} 页...')
    url = f'{base_url}?q={query}&scope=ori&haspic=1&Refer=g&page={page}'

    try:
        # 请求页面，禁用 SSL 验证并设置超时
        response = session.get(url, headers=headers, cookies=cookies, timeout=10, verify=False)

        if response.status_code != 200:
            print(f'第 {page} 页请求失败，状态码：{response.status_code}')
            continue

        # 解析 HTML
        soup = BeautifulSoup(response.text, 'html.parser')

        # 查找所有微博卡片
        cards = soup.find_all('div', class_='card-wrap')
        for card in cards:
            try:
                # 查找图片容器
                img_container = card.find('div', {'node-type': 'feed_list_media_prev'})
                if img_container:
                    imgs = img_container.find_all('img')

                    # 判断是否有 9 张图片
                    if len(imgs) == 9:
                        # 获取微博 ID
                        mid = card['mid'] if 'mid' in card.attrs else str(int(time.time()))

                        # 创建文件夹
                        folder_path = os.path.join(output_dir, mid)
                        os.makedirs(folder_path, exist_ok=True)

                        # 下载图片
                        for idx, img in enumerate(imgs):
                            img_url = img['src']

                            # 修复图片 URL
                            if img_url.startswith('//'):
                                img_url = 'https:' + img_url  # 补全协议头
                            elif not img_url.startswith('http'):
                                img_url = 'https://' + img_url

                            # 替换为高清大图 URL
                            img_url = img_url.replace('thumb150', 'large')

                            # 下载图片（重试 3 次）
                            for img_attempt in range(3):
                                try:
                                    img_data = session.get(img_url, timeout=10, verify=False).content
                                    with open(os.path.join(folder_path, f'{idx + 1}.jpg'), 'wb') as f:
                                        f.write(img_data)
                                    break
                                except Exception as img_e:
                                    print(f"图片下载失败，重试 {img_attempt + 1}/3：{img_e}")
                            else:
                                print(f"图片 {img_url} 下载失败，跳过...")

                        print(f'保存微博 {mid} 的图片成功')

            except Exception as e:
                print(f'处理失败：{e}')


    except Exception as e:
        print(f'第 {page} 页处理失败：{e}')

print('所有页面处理完成。')
