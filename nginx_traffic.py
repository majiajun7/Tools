import sys
from datetime import datetime, timedelta

# 计算每个 server_name 的流量并返回字典
def calculate_traffic(log_lines):
    traffic = {}
    for line in log_lines:
        # 按空格分割日志行
        parts = line.split()
        if len(parts) < 7:
            continue
        # 获取时间戳和 server_name
        timestamp = datetime.strptime(parts[3][1:], '%d/%b/%Y:%H:%M:%S')
        server_name = parts[6]
        # 如果时间戳在当前时间的前30秒以内，则将其计入流量
        if timestamp > datetime.now() - timedelta(seconds=30):
            # 获取响应大小并将其转换为字节数
            try:
                response_size = int(parts[9])
            except ValueError:
                continue
            # 增加 server_name 的流量计数器
            if server_name in traffic:
                traffic[server_name] += response_size
            else:
                traffic[server_name] = response_size
    return traffic

# 将字节数转换为 bps 并打印结果
def print_traffic(traffic):
    for server_name, traffic_bytes in traffic.items():
        traffic_bps = traffic_bytes / 30
        print(f"{server_name}: {traffic_bps:.2f} bps")

if __name__ == '__main__':
    # 读取日志文件路径参数
    if len(sys.argv) < 2:
        print("Usage: python monitor.py <log_file_path>")
        sys.exit(1)
    log_file_path = sys.argv[1]
    # 读取日志文件的最后30秒内容
    with open(log_file_path, 'r') as log_file:
        log_lines = log_file.readlines()
    traffic = calculate_traffic(log_lines)
    print_traffic(traffic)
