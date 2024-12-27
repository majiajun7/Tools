import argparse

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup


def get_blacklist_status_with_selenium(ip_address):
    """
    使用 Selenium 模拟用户在 MXToolbox 上查询 IP 黑名单状态
    """
    # 初始化 WebDriver
    options = webdriver.ChromeOptions()
    options.add_argument('--headless')  # 使用无头模式
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    # 访问 MXToolbox
    url = "https://mxtoolbox.com/SuperTool.aspx"
    driver.get(url)

    # 等待页面加载
    WebDriverWait(driver, 10).until(
        lambda d: d.execute_script('return document.readyState') == 'complete'
    )

    # 输入 IP 地址
    input_field = driver.find_element(By.ID, "txtInput2")
    input_field.clear()
    input_field.send_keys(ip_address)

    # 设置隐藏的命令为 'blacklist'
    driver.execute_script("$('#hiddenCommand').text('blacklist');")

    # 调用 JavaScript 函数执行“Blacklist Check”查询
    driver.execute_script("doLookup2('primary');")

    # 等待查询结果
    WebDriverWait(driver, 20).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, ".table.table-striped.table-bordered.table-condensed.tool-result-table"))
    )

    # 从表中提取数据
    result_table = driver.find_element(By.CSS_SELECTOR,
                                       ".table.table-striped.table-bordered.table-condensed.tool-result-table")
    table_html = result_table.get_attribute('outerHTML')

    # 关闭浏览器
    driver.quit()

    return table_html


if __name__ == '__main__':
    mail_parser = argparse.ArgumentParser()
    mail_parser.add_argument('--check_ip', action="store", required=True)
    arguments = mail_parser.parse_args()


    # 模拟查询并获取结果
    blacklist_html = get_blacklist_status_with_selenium(arguments.check_ip)
    # print(blacklist_html)

    # 若返回结果包含表元素，则判断是否在指定黑名单列表内
    if "table table-striped table-bordered table-condensed tool-result-table" in blacklist_html:
        # 使用 BeautifulSoup 解析 HTML
        soup = BeautifulSoup(blacklist_html, 'html.parser')

        # 找到表格
        table = soup.find('table', {'class': 'tool-result-table'})

        # 解析表头，将第一列的标题设置为 "Status"，忽略最后一列
        headers = ['Status'] + [th.text.strip() for th in table.find('thead').find_all('th')[1:-1]]

        # 解析表格数据
        data = []
        for row in table.find('tbody').find_all('tr'):
            row_data = {}
            for idx, td in enumerate(row.find_all('td')):
                header = headers[idx] if idx < len(headers) else f"Column {idx+1}"
                row_data[header] = td.get_text(strip=True)
            data.append(row_data)

        # 输出解析后的数据
        blacklist = ["Spamhaus ZEN"]
        for row in data:
            if row["Status"] == "LISTED":
                if row["Blacklist"] in blacklist:
                    print(1)
                    break
        else:
            print(0)
    else:
        exit(1)
