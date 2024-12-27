import requests
from urllib.parse import urlparse
import json
from datetime import datetime, timedelta
import pandas as pd
import tkinter as tk
from tkinter import ttk, scrolledtext
from typing import Dict, List
from queue import Queue, Empty
import threading
from concurrent.futures import ThreadPoolExecutor
from functools import partial


class CodeStatistics:
    def __init__(self, root):
        self.root = root
        self.root.title("远程代码统计工具")
        self.root.geometry("800x800")

        self.message_queue = Queue()
        self.is_processing = False
        self.current_token = None

        # GitLab API基础URL
        self.gitlab_base_url = "http://gitlab.info.dbappsecurity.com.cn/api/v4"

        # 设置线程池大小（API请求使用线程池即可）
        self.max_workers = 20

        self._init_ui()

    def _get_project_id(self, url: str) -> str:
        """从URL中提取项目ID"""
        try:
            # 先尝试通过API搜索项目
            path = urlparse(url).path.strip('/')
            if path.endswith('.git'):
                path = path[:-4]  # 移除.git后缀

            # 直接通过路径获取项目
            encoded_path = requests.utils.quote(path, safe='')
            response = requests.get(
                f"{self.gitlab_base_url}/projects/{encoded_path}",
                headers=self._get_headers(self.current_token)
            )

            if response.status_code == 200:
                return str(response.json()['id'])

            # 如果直接获取失败，尝试搜索
            project_name = path.split('/')[-1]

            # 使用分页获取所有项目
            all_projects = []
            page = 1
            while True:
                response = requests.get(
                    f"{self.gitlab_base_url}/projects",
                    headers=self._get_headers(self.current_token),
                    params={
                        'search': project_name,
                        'membership': True,
                        'per_page': 100,
                        'page': page,
                        'order_by': 'name',
                        'sort': 'asc'
                    }
                )

                if response.status_code != 200:
                    raise Exception(f"搜索项目失败: {response.text}")

                projects = response.json()
                if not projects:  # 如果没有更多项目了
                    break

                all_projects.extend(projects)
                page += 1

                # 为了避免过多请求，设置一个合理的上限
                if page > 10:  # 最多获取1000个项目
                    break

            print(f"找到 {len(all_projects)} 个候选项目")  # 调试信息

            # 首先尝试完全匹配（不区分大小写）
            for project in all_projects:
                if project['path_with_namespace'].lower() == path.lower():
                    print(f"找到完全匹配: {project['path_with_namespace']}")
                    return str(project['id'])

            # 如果没有完全匹配，尝试部分匹配
            for project in all_projects:
                if project['path_with_namespace'].lower().endswith(path.lower()):
                    print(f"找到部分匹配: {project['path_with_namespace']}")
                    return str(project['id'])

            # 如果还是找不到，尝试只匹配项目名
            for project in all_projects:
                if project['path'].lower() == project_name.lower():
                    print(f"找到项目名匹配: {project['path_with_namespace']}")
                    return str(project['id'])

            # 如果还是找不到，尝试模糊匹配
            for project in all_projects:
                if project_name.lower() in project['path_with_namespace'].lower():
                    print(f"找到模糊匹配: {project['path_with_namespace']}")
                    return str(project['id'])

            # 打印所有找到的项目，帮助调试
            print("所有找到的项目:")
            for project in all_projects:
                print(f"- {project['path_with_namespace']}")

            raise Exception(f"找不到项目: {path}")

        except Exception as e:
            raise Exception(f"获取项目ID失败: {str(e)}")

    def _get_headers(self, token: str) -> Dict:
        """构建API请求头"""
        return {
            'PRIVATE-TOKEN': token,
            'Content-Type': 'application/json',
            'Accept': 'application/json'  # 明确指定接受JSON响应
        }

    def _get_commits(self, project_id: str, headers: Dict, year: str = None, month: str = None) -> List[Dict]:
        """获取提交记录"""
        commits = []
        page = 1
        per_page = 100

        # 构建日期过滤参数
        params = {'per_page': per_page, 'all': True}
        if year:
            if month:
                # 如果指定了月份
                start_date = f"{year}-{month.zfill(2)}-01T00:00:00Z"
                if month == '12':
                    next_year = str(int(year) + 1)
                    end_date = f"{next_year}-01-01T00:00:00Z"
                else:
                    next_month = str(int(month) + 1).zfill(2)
                    end_date = f"{year}-{next_month}-01T00:00:00Z"
            else:
                # 如果只指定���年份
                start_date = f"{year}-01-01T00:00:00Z"
                end_date = f"{int(year) + 1}-01-01T00:00:00Z"

            params.update({
                'since': start_date,
                'until': end_date
            })

        while True:
            params['page'] = page
            response = requests.get(
                f"{self.gitlab_base_url}/projects/{project_id}/repository/commits",
                headers=headers,
                params=params
            )

            if response.status_code != 200:
                raise Exception(f"获取提交记录失败: {response.text}")

            page_commits = response.json()
            if not page_commits:
                break

            commits.extend(page_commits)
            page += 1

        return commits

    def _get_commit_diff(self, project_id: str, commit_id: str, headers: Dict) -> Dict:
        """获取单个提交的差异统计"""
        response = requests.get(
            f"{self.gitlab_base_url}/projects/{project_id}/repository/commits/{commit_id}/diff",
            headers=headers
        )

        if response.status_code != 200:
            return {'additions': 0, 'deletions': 0, 'files_changed': 0}

        diffs = response.json()
        additions = sum(len([l for l in d.get('diff', '').split('\n') if l.startswith('+')]) for d in diffs)
        deletions = sum(len([l for l in d.get('diff', '').split('\n') if l.startswith('-')]) for d in diffs)
        files_changed = len(diffs)

        return {
            'additions': additions,
            'deletions': deletions,
            'files_changed': files_changed
        }

    def _analyze_project(self, url: str, token: str, year: str = None, month: str = None) -> Dict:
        """分析单个项目"""
        try:
            # 保存token用于_get_project_id方法
            self.current_token = token

            project_id = self._get_project_id(url)
            print(f"项目 {url} 的ID为: {project_id}")  # 调试信息

            headers = self._get_headers(token)
            project_name = url.split('/')[-1].replace('.git', '')

            # 获取所有提交
            commits = self._get_commits(project_id, headers, year, month)
            print(f"找到 {len(commits)} 个提交")  # 调试信息

            # 按作者统计
            stats = {}
            for commit in commits:
                author_email = commit['author_email']

                # 修改时间解析逻辑
                try:
                    # 尝试第一种格式 (带时区偏移)
                    commit_date = datetime.strptime(commit['created_at'].split('+')[0], '%Y-%m-%dT%H:%M:%S.%f')
                except ValueError:
                    try:
                        # 尝试第二种格式 (UTC格式)
                        commit_date = datetime.strptime(commit['created_at'], '%Y-%m-%dT%H:%M:%S.%fZ')
                    except ValueError:
                        # 如果还是失败，尝试不带毫秒的格式
                        try:
                            commit_date = datetime.strptime(commit['created_at'].split('+')[0], '%Y-%m-%dT%H:%M:%S')
                        except ValueError:
                            print(f"警告：无法解析时间格式 {commit['created_at']}，跳过此提交")
                            continue

                # 获取提交的统计信息
                diff_stats = self._get_commit_diff(project_id, commit['id'], headers)

                # 生成统计键
                if year and not month:
                    month_str = commit_date.strftime('%m')
                    stats_key = f"{project_name}|{author_email}|{year}-{month_str}"
                else:
                    stats_key = f"{project_name}|{author_email}"

                if stats_key not in stats:
                    stats[stats_key] = {
                        'project': project_name,
                        'author': author_email,
                        'year': year if year else '',
                        'month': month if month else commit_date.strftime('%m') if year else '',
                        'insertions': 0,
                        'deletions': 0,
                        'files_changed': 0,
                        'commits': 0
                    }

                stats[stats_key]['insertions'] += diff_stats['additions']
                stats[stats_key]['deletions'] += diff_stats['deletions']
                stats[stats_key]['files_changed'] += diff_stats['files_changed']
                stats[stats_key]['commits'] += 1

            return url, stats, None

        except Exception as e:
            return url, None, str(e)

    def _process_remote_repositories(self, urls: List[str], token: str):
        try:
            merged_stats = {}
            total_repos = len(urls)
            completed = 0

            year = self.year_var.get().strip()
            month = self.month_var.get().strip()

            # 使用线程池处理
            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                analyze_func = partial(self._analyze_project, token=token, year=year, month=month)
                futures = {executor.submit(analyze_func, url): url for url in urls}

                for future in futures:
                    url, stats, error = future.result()
                    completed += 1

                    if error:
                        print(f"处理项目 {url} 失败: {error}")
                        self.message_queue.put({
                            'type': 'progress',
                            'value': completed,
                            'detail': f"处理失败 ({completed}/{total_repos}): {url}"
                        })
                        continue

                    # 合并统计结果
                    for stats_key, stats_data in stats.items():
                        if stats_key not in merged_stats:
                            merged_stats[stats_key] = stats_data.copy()
                        else:
                            for key in ['insertions', 'deletions', 'files_changed', 'commits']:
                                merged_stats[stats_key][key] += stats_data[key]

                    self.message_queue.put({
                        'type': 'progress',
                        'value': completed,
                        'detail': f"已完成 {completed}/{total_repos} - {url}"
                    })

            # 生成报告
            if merged_stats:
                self._generate_report(merged_stats)
                self.message_queue.put({
                    'type': 'complete',
                    'success': True,
                    'message': f"统计完成！共处理 {completed} 个仓库"
                })

        except Exception as e:
            self.message_queue.put({
                'type': 'complete',
                'success': False,
                'message': f"统计失败：{str(e)}"
            })
        finally:
            self.is_processing = False

    def _init_ui(self):
        # 创建说明标签
        label = ttk.Label(self.root, text="请输入Git仓库地址（每行一个）")
        label.pack(pady=10)

        # 创建仓库地址输入框
        self.repo_text = scrolledtext.ScrolledText(self.root, height=6)
        self.repo_text.pack(padx=10, pady=5, fill="x")

        # 认证信息框架
        auth_frame = ttk.LabelFrame(self.root, text="认证信息")
        auth_frame.pack(padx=10, pady=5, fill="x")

        # Token输入框（替换用户名和密码输入框）
        ttk.Label(auth_frame, text="API Token:").grid(row=0, column=0, padx=5, pady=5)
        self.token_var = tk.StringVar()
        self.token_entry = ttk.Entry(auth_frame, textvariable=self.token_var, show="*")
        self.token_entry.grid(row=0, column=1, padx=5, pady=5)

        # 年份和月份选择框架
        date_frame = ttk.Frame(self.root)
        date_frame.pack(pady=5)

        ttk.Label(date_frame, text="统计年份:").pack(side="left", padx=5)
        current_year = datetime.now().year
        self.year_var = tk.StringVar(value=str(current_year))
        self.year_entry = ttk.Entry(date_frame, textvariable=self.year_var, width=6)
        self.year_entry.pack(side="left", padx=5)

        ttk.Label(date_frame, text="月份:").pack(side="left", padx=5)
        self.month_var = tk.StringVar()
        self.month_entry = ttk.Entry(date_frame, textvariable=self.month_var, width=4)
        self.month_entry.pack(side="left", padx=5)
        ttk.Label(date_frame, text="(留空表示统计整年)").pack(side="left", padx=5)

        # 按钮框
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(pady=10)

        # 开始统计按钮
        start_btn = ttk.Button(btn_frame, text="开始统计", command=self.start_statistics)
        start_btn.pack(side="left", padx=5)

        # 状态标签
        self.status_label = ttk.Label(self.root, text="")
        self.status_label.pack(pady=10)

        # 进度条
        self.progress_bar = ttk.Progressbar(self.root, length=300, mode='determinate')
        self.progress_bar.pack(pady=10)

        # 详细进度标签
        self.detail_label = ttk.Label(self.root, text="")
        self.detail_label.pack(pady=5)

    def start_statistics(self):
        if self.is_processing:
            self.status_label['text'] = "正在处理中，请等待..."
            return

        urls = self._parse_repo_urls()
        if not urls:
            self.status_label['text'] = "请输入Git仓库地址！"
            return

        token = self.token_var.get()  # 使用token而不是用户名密码

        if not token:
            self.status_label['text'] = "请输入API Token！"
            return

        self.is_processing = True
        self.status_label['text'] = "正在统计..."
        self.progress_bar['maximum'] = len(urls)
        self.progress_bar['value'] = 0
        self.detail_label['text'] = ""

        # 启动处理线程，只传递urls和token
        thread = threading.Thread(target=self._process_remote_repositories,
                                  args=(urls, token))
        thread.daemon = True
        thread.start()

        # 启动UI更新
        self._update_ui()

    def _parse_repo_urls(self) -> List[str]:
        """解析输入的仓库地址"""
        text = self.repo_text.get("1.0", tk.END).strip()
        if not text:
            return []
        return [url.strip() for url in text.split('\n') if url.strip()]

    def _update_ui(self):
        """更新UI的循环"""
        try:
            while True:
                try:
                    message = self.message_queue.get_nowait()

                    if message['type'] == 'progress':
                        self.progress_bar['value'] = message['value']
                        self.detail_label['text'] = message['detail']
                        # 添加处理进度到窗口标题
                        total = self.progress_bar['maximum']
                        current = message['value']
                        self.root.title(f"远程代码统计工具 - 进度: {current}/{total}")

                    elif message['type'] == 'complete':
                        self.status_label['text'] = message['message']
                        self.detail_label['text'] = ""
                        self.root.title("远程代码统计工具")
                        self.is_processing = False
                        return

                except Empty:
                    break

            self.root.after(100, self._update_ui)

        except Exception as e:
            self.status_label['text'] = f"UI更新错误：{str(e)}"
            self.is_processing = False

    def _generate_report(self, stats: Dict):
        # 转换为DataFrame
        data = []
        for stats_key, stats_data in stats.items():
            row = {
                '项目': stats_data['project'],
                '作者': stats_data['author'],
                '年份': stats_data['year'],
                '月份': stats_data['month'],
                '提交次数': stats_data['commits'],
                '修改文件数': stats_data['files_changed'],
                '增加行数': stats_data['insertions'],
                '删除行数': stats_data['deletions'],
                '净修改行数': stats_data['insertions'] - stats_data['deletions']
            }
            data.append(row)

        df = pd.DataFrame(data)

        # 按项目、年月和作者排序
        df = df.sort_values(['项目', '年份', '月份', '作者'])

        # 保存为Excel文件
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        year = self.year_var.get().strip()
        month = self.month_var.get().strip()
        date_str = f"{year}{'_' + month if month else ''}"
        output_path = f'代码统计报告_{date_str}_{timestamp}.xlsx'
        df.to_excel(output_path, index=False)


if __name__ == '__main__':
    root = tk.Tk()
    app = CodeStatistics(root)
    root.mainloop()
