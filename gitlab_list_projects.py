import requests

# GitLab地址和API路径
GITLAB_URL = 'http://gitlab.info.dbappsecurity.com.cn'  # 请替换为你的GitLab实例的URL
API_URL = f'{GITLAB_URL}/api/v4/projects'

# 管理员的私人访问令牌
PRIVATE_TOKEN = 'glpat-BiTbRsSqr_z66Wy5EJTQ'  # 这里填入管理员的Personal Access Token


# 获取所有项目URL的函数
def get_gitlab_project_urls():
    # GitLab API请求头
    headers = {
        'Authorization': f'Bearer {PRIVATE_TOKEN}'
    }

    # 存储所有项目URL的列表
    project_urls = []

    # 初始页码（API分页）
    page = 1
    per_page = 1000  # 每次获取100个项目

    while True:
        # 请求获取项目列表
        response = requests.get(
            API_URL,
            headers=headers,
            params={'page': page, 'per_page': per_page}
        )

        # 检查响应状态码
        if response.status_code != 200:
            print(f"请求失败: {response.status_code}, {response.text}")
            break

        projects = response.json()

        # 如果没有更多项目，停止循环
        if not projects:
            break

        # 提取项目的URL
        for project in projects:
            project_url = project.get('web_url')
            if project_url:
                project_urls.append(project_url)

        # 增加页码，继续获取下一个批次
        page += 1

    return project_urls


# 主函数，输出所有项目的URL到文件
def main():
    project_urls = get_gitlab_project_urls()
    if project_urls:
        print(f"共获取到 {len(project_urls)} 个项目的URL。")

        # 输出到文本文件
        with open('gitlab_project_urls.txt', 'w') as file:
            for url in project_urls:
                file.write(url + '\n')  # 每个URL写入一行

        print("所有项目URL已输出到 'gitlab_project_urls.txt'.")
    else:
        print("没有找到项目。")


if __name__ == '__main__':
    main()
