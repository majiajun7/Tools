import requests
from bs4 import BeautifulSoup
import time


class Gitlab:
    def __init__(self, username, password, url):
        self.url = url
        token = []
        url = "http://%s/users/sign_in" % self.url
        response = requests.get(url, )
        html_text = response.text
        # print(html_text)
        soup = BeautifulSoup(html_text, "html")
        for i in soup.find_all(name="meta"):  # 搜html标签名，返回一个element对象
            if "name" in i.attrs:
                if i.attrs["name"] == "csrf-token":
                    token.append(i.attrs["content"])
                    token.append(response.cookies.get("_gitlab_session"))
        data = {"utf8": "✓",
                "authenticity_token": token[0],
                "user[login]": username,
                "user[password]": password,
                "user[remember_me]": "0"}
        cookies = {
            "_gitlab_session": token[1]
        }
        response = requests.post(url, data, cookies=cookies, allow_redirects=False)
        self.known_sign_in = response.cookies.get("known_sign_in")
        self.gitlab_session = response.cookies.get("_gitlab_session")

    def add_user(self, cn_username, en_username):
        authenticity_token = None
        url = "http://%s/admin/users/new" % self.url
        cookies = {
            "known_sign_in": self.known_sign_in,
            "_gitlab_session": self.gitlab_session,
            "sidebar_collapsed": "false"
        }
        response = requests.get(url, cookies=cookies)
        html_text = response.text
        soup = BeautifulSoup(html_text, "html")
        for i in soup.find_all(name="meta"):  # 搜html标签名，返回一个element对象
            if "name" in i.attrs:
                if i.attrs["name"] == "csrf-token":  # 遍历meta标签name属性
                    authenticity_token = i.attrs["content"]

        url = "http://%s/admin/users" % self.url
        files = (("utf8", (None, "✓")),
                 ("authenticity_token", (None, authenticity_token)),
                 ('user[name]', (None, cn_username)),
                 ('user[username]', (None, en_username)),
                 ('user[email]', (None, '%s@dbappsecurity.com.cn' % en_username)),
                 ('user[projects_limit]', (None, '15')),
                 ('user[can_create_group]', (None, '0')),
                 ('user[can_create_group]', (None, '1')),
                 ('user[access_level]', (None, 'regular')),
                 ('user[external]', (None, '0')),
                 ('user[avatar]', ("", '', "application/octet-stream")),
                 ('user[skype]', (None, '')),
                 ('user[linkedin]', (None, '')),
                 ('user[twitter]', (None, '')),
                 ('user[website_url]', (None, '')),
                 ('user[note]', (None, '')))
        current_cookies = {
            "known_sign_in": self.known_sign_in,
            "_gitlab_session": self.gitlab_session,
            "sidebar_collapsed": "false"
        }
        response = requests.post(url, files=files, cookies=current_cookies)
        print(response.text)
        if response.text.find("已经") != -1:
            print("%s error:用户信息已经被使用" % time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()))
        if response.text.find("用户已成功创建") != -1:
            print("%s info:用户创建成功 %s %s" % (time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()), cn_username, en_username))


if __name__ == "__main__":
    git = Gitlab("root", "4&!$Qz$V&p^sdsQ8", "gitlab.info.dbappsecurity.com.cn")
    git.add_user("test111", "test111")
