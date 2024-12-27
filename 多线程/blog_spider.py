import requests
from bs4 import BeautifulSoup

urls = [f'https://www.cnblogs.com/sitehome/p/{page}' for page in range(1, 200000 + 1)]


def get_metadata(url):
    response = requests.get(url)
    return response.text


def parse_metadata(html):
    bs = BeautifulSoup(html, 'html.parser')
    links = bs.find_all('a', class_='post-item-title')
    return [link.get_text() for link in links]


if __name__ == '__main__':
    print(parse_metadata(get_metadata(urls[0])))
