import sys
import math
import time
from concurrent.futures import ThreadPoolExecutor


# 定义函数：计算从 2 到 max_num 范围内的素数
def compute_primes(max_num):
    primes = []
    for num in range(2, max_num + 1):
        is_prime = True
        for i in range(2, int(math.sqrt(num)) + 1):
            if num % i == 0:
                is_prime = False
                break
        if is_prime:
            primes.append(num)
    return primes


# 主函数
def main():
    max_num = 1000000  # 设置计算范围
    num_threads = 8  # 设置线程数

    # 记录开始时间
    start_time = time.time()

    # 创建线程池并行计算
    with ThreadPoolExecutor(max_workers=num_threads) as executor:
        futures = [executor.submit(compute_primes, max_num) for _ in range(num_threads)]
        results = [future.result() for future in futures]

    # 记录结束时间
    end_time = time.time()

    # 输出执行时间
    print(f"使用 {num_threads} 个线程计算素数的时间: {end_time - start_time:.2f} 秒")


if __name__ == "__main__":
    main()
