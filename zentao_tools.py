import requests, hashlib, time

class Zentao:
    def __init__(self):
        self.host = "http://10.20.121.145/zentaopms/www/api.php?"
        self.code = "majiajun"

    def get_project(self):
        url = '%scode=%s&time=%d&token=%s&m=project&f=view&t=json&projectID=1182' % (self.host, self.code, int(time.time()), self.get_token())
        response = requests.get(url)
        result = response.json()
        print(result)

    @staticmethod
    def get_token():
        timestamp = int(time.time())
        content = "majiajunc9116cfd45998c1a4e2ec340638ed989%d" % timestamp
        md5 = hashlib.md5()
        md5.update(content.encode('utf-8'))
        return md5.hexdigest()


if __name__ == "__main__":
    run = Zentao()
    print(run.get_token())
    run.get_project()
