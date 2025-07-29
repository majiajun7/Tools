import urllib3
from datetime import datetime, timedelta
from elasticsearch import Elasticsearch
from elasticsearch.exceptions import NotFoundError

# 全局禁用警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 初始化Elasticsearch客户端
es = Elasticsearch("https://127.0.0.1:62941", basic_auth=("elastic", "Ng4bHG%DYI") ,verify_certs=False)


def delete_old_indices_without_ilm(es_client, days=60):
    """
    删除大于指定天数且不包含ILM策略的索引
    :param es_client: Elasticsearch客户端
    :param days: 超过的天数，默认90天
    """
    cutoff_date = datetime.now() - timedelta(days=days)
    cutoff_timestamp = int(cutoff_date.timestamp() * 1000)  # 转换为毫秒时间戳

    try:
        # 获取所有索引
        indices = es_client.cat.indices(format="json")
        for index in indices:
            index_name = index['index']

            # 获取索引的元数据
            try:
                index_metadata = es_client.indices.get(index=index_name)
                index_settings = index_metadata[index_name].get("settings", {}).get("index", {})
                ilm_policy = index_settings.get("lifecycle", {}).get("name")
                creation_date = int(index_settings.get("creation_date", 0))

                # 判断是否符合删除条件
                if not ilm_policy and creation_date < cutoff_timestamp:
                    print(f"Deleting index: {index_name}")
                    # es_client.indices.delete(index=index_name)
            except NotFoundError:
                print(f"Index not found: {index_name}, skipping.")
    except Exception as e:
        print(f"Error occurred: {e}")


# 调用删除函数
delete_old_indices_without_ilm(es)
