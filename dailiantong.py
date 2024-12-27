import re
import requests
import time

all_orders = set()


def scan_orders(source_text):
    regex_pattern = re.compile(
        r'SerialNo#引号:#引号(.*?)#引号,#引号Z.*?#引号Title#引号:#引号(.*?)#引号.*?#引号Price#引号:(.*?),#引号.*?#引号Create#引号:#引号(.*?)#引号,#引号',
        re.S)
    match_results = regex_pattern.findall(source_text)

    for order_number, title, price, supplier_name in match_results:
        if order_number == "":
            continue

        if order_number not in all_orders:
            all_orders.add(order_number)
            should_grab(order_number, title, float(price))


def should_grab(order_number, title, price):
    # Implement the grabbing logic here as needed
    pass


def fetch_king_orders():
    api_url = "http://server.dailiantong.com.cn/API/Service.ashx?Action=LevelOrderList"
    post_data = "IsPublic=1&GameID=107&ZoneID=1030&ServerID=0&Price_Str=&SearchType=%E6%89%80%E6%9C%89%E7%B1%BB%E5%88%AB&SearchStr=%E6%9D%8E%E7%99%BD&Sort_Str=&PubCancel=0&SettleHour=0&PageIndex=1&PageSize=50&FilterType=0&UserID=4080259&SubUserID=0&TimeStamp=1692641521&authVers=1.0&format=json&signmethod=md5&Sign=7db7360b67d47e8d6f94d4d3a1fe6aa9"
    response = requests.post(api_url, data=post_data)
    response_text = response.text
    return response_text


def start_monitoring():
    while True:
        king_source_text = fetch_king_orders()
        scan_orders(king_source_text)
        title_count = len(all_orders)
        global execution_count
        execution_count += 1
        print(f"Scan speed: {round(execution_count / clock_execution_count, 1)} times/1s")
        time.sleep(1)


def main():
    global execution_count
    execution_count = 0
    global clock_execution_count
    clock_execution_count = 0
    thread_pool = []

    # Start monitoring thread here
    start_monitoring()


if __name__ == "__main__":
    main()
