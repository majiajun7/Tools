from pymongo import MongoClient

# 连接MongoDB复制集
client = MongoClient("mongodb://admin:123456@10.50.67.35:27017,10.50.67.35:27018,10.50.67.35:27019")

# 选择数据库和集合
db = client['test']
collection = db['test']

# 插入一条数据
data = {
    "key": "value",
    "foo": "bar"
}

result = collection.insert_one(data)
print("插入成功，文档ID为:", result.inserted_id)
