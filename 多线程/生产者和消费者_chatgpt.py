from multiprocessing import Process, Manager

import requests
from bs4 import BeautifulSoup

urls = [f'https://www.cnblogs.com/sitehome/p/{page}' for page in range(1, 20000 + 1)]


def get_metadata(url):
    response = requests.get(url)
    return response.text


def parse_metadata(html):
    bs = BeautifulSoup(html, 'html.parser')
    links = bs.find_all('a', class_='post-item-title')
    return [link.get_text() for link in links]


def producer(url_queue, html_queue):
    while not url_queue.empty():
        url = url_queue.get()
        print(f"Producer {Process().name} - url_queue_size: {url_queue.qsize()}")
        result = get_metadata(url)
        html_queue.put(result)


def consumer(html_queue, file_content):
    while True:
        html = html_queue.get()
        if html is None:
            break
        print(f"Consumer {Process().name} - html_queue_size: {html_queue.qsize()}")
        titles = parse_metadata(html)
        for title in titles:
            file_content.append(str(title) + '\n')


if __name__ == '__main__':
    manager = Manager()
    url_queue = manager.Queue()
    html_queue = manager.Queue()
    file_content = manager.list()

    for url in urls:
        url_queue.put(url)

    producer_processes = []
    for i in range(100):  # 修改这里以设置生产者进程数量
        p = Process(target=producer, args=(url_queue, html_queue))
        p.start()
        producer_processes.append(p)

    consumer_processes = []
    for i in range(100):  # 修改这里以设置消费者进程数量
        p = Process(target=consumer, args=(html_queue, file_content))
        p.start()
        consumer_processes.append(p)

    for p in producer_processes:
        p.join()

    # 插入哨兵值，以便消费者进程知道何时退出
    for _ in consumer_processes:
        html_queue.put(None)

    for p in consumer_processes:
        p.join()

    # 在主进程里将内容写入文件
    with open('test.txt', 'w', encoding='utf-8') as file:
        for line in file_content:
            file.write(line)
