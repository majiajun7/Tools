import redis.sentinel

# 创建哨兵客户端连接池
sentinel = redis.sentinel.Sentinel([('10.50.67.51', '32000')], socket_timeout=0.1)

# 获取 Redis 主节点的地址
master_address = sentinel.discover_master('mymaster')


# 创建 Redis 客户端连接池
redis_client = redis.StrictRedis(host=master_address[0], port=master_address[1])

# 连接 Redis，执行一些操作
# redis_client.set('key', 'value')
value = redis_client.get('key')
print(value)
