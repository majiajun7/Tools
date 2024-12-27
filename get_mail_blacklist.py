import argparse
import requests
from bs4 import BeautifulSoup


def get_temp_auth_key(api_url):
    try:
        response = requests.get(api_url)
        response.raise_for_status()
        data = response.json()
        return data.get("TempAuthKey")
    except requests.RequestException as e:
        print(f"获取 TempAuthKey 出错: {e}")
        return None


def do_lookup(command, argument, result_index, temp_auth_key):
    try:
        command = command.strip().lower()
        argument = argument.strip()
        data = {
            'command': command,
            'argument': argument,
            'resultIndex': result_index,
            'disableRhsbl': True,
            'format': 2
        }

        headers = {'TempAuthorization': temp_auth_key} if temp_auth_key else {}
        response = requests.get("https://mxtoolbox.com/api/v1/Lookup", params=data, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"发生错误: {e}")
        return None


def parse_blacklist_results(json_data):
    html_content = json_data.get("HTML_Value", "")
    soup = BeautifulSoup(html_content, 'html.parser')
    table = soup.find('table')
    if table:
        headers = ['Status'] + [th.text.strip() for th in table.find('thead').find_all('th')[1:-1]]
        data = []
        for row in table.find('tbody').find_all('tr'):
            row_data = {headers[idx]: td.get_text(strip=True) for idx, td in enumerate(row.find_all('td')) if
                        idx < len(headers)}
            data.append(row_data)
        return data
    return []


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check_ip', action="store", required=True)
    args = parser.parse_args()

    temp_auth_key = get_temp_auth_key("https://mxtoolbox.com/api/v1/user")
    blacklist_json = do_lookup("blacklist", args.check_ip, 1, temp_auth_key)
    results = parse_blacklist_results(blacklist_json)

    blacklist = ["Spamhaus ZEN"]
    for row in results:
        if row["Status"] == "LISTED" and row["Blacklist"] in blacklist:
            print(1)
            break
    else:
        print(0)
