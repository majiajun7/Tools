import blog_spider
import threading
import time
import sys


def multi_thread():
    threads = []
    for url in blog_spider.urls:
        threads.append(
            threading.Thread(target=blog_spider.get_metadata, args=(url,))
        )

    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join()


if __name__ == '__main__':
    begin = time.time()
    multi_thread()
    end = time.time()
    print("multi task total: %.2f seconds" % (end - begin))
