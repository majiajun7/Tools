import queue
import random
import time

import blog_spider
import threading


def producer(url_queue: queue.Queue, html_queue: queue.Queue):
    while True:
        url = url_queue.get()
        print(threading.current_thread().name, 'url_queue_size:%d' % url_queue.qsize())
        result = blog_spider.get_metadata(url)
        html_queue.put(result)
        # time.sleep(random.randint(1, 2))


def consumer(html_queue: queue.Queue, file):
    while True:
        html = html_queue.get()
        print(threading.current_thread().name, 'html_queue_size:%d' % html_queue.qsize())
        titles = blog_spider.parse_metadata(html)
        for title in titles:
            file.write(str(title) + '\n')
        # time.sleep(random.randint(1, 2))


if __name__ == '__main__':
    url_queue = queue.Queue()
    html_queue = queue.Queue()
    for url in blog_spider.urls:
        url_queue.put(url)

    for i in range(1000):
        t = threading.Thread(target=producer, args=(url_queue, html_queue), name=f'producer{i}')
        t.start()

    file = open('test.txt', 'w', encoding='utf-8')
    for i in range(1000):
        t = threading.Thread(target=consumer, args=(html_queue, file), name=f'consumer{i}')
        t.start()
