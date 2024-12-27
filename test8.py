import requests
import time
import datetime

# 配置日志文件路径
log_file_path = "api_test_log.txt"

# 测试的接口URL
url = "https://ltc-file.dbappsecurity.com.cn/xbb/lowCode/ding0434d73b09f8fd4e/25/147_release.js?_t=1711532296996"

# 请求间隔时间，单位为秒（例如，300秒等于每5分钟发送一次请求）
request_interval = 1


def log_message(message):
    """将消息记录到日志文件"""
    with open(log_file_path, "a") as log_file:
        log_file.write(f"{message}\n")


while True:
    try:
        # 发送GET请求
        response = requests.get(url)
        # 构建日志信息，包括时间戳、状态码和响应体的前100个字符
        log_info = f"{datetime.datetime.now()}: Status Code: {response.status_code}, Response: {response.text[:100]}"
        print(log_info)  # 打印日志信息
        log_message(log_info)  # 将日志信息写入文件
    except Exception as e:
        # 记录异常信息
        error_info = f"{datetime.datetime.now()}: Error occurred - {e}"
        print(error_info)
        log_message(error_info)

    # 等待指定的请求间隔时间
    time.sleep(request_interval)
