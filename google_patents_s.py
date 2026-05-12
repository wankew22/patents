from DrissionPage import ChromiumOptions, ChromiumPage
from selectolax.parser import HTMLParser
from datetime import datetime, timedelta
import json
import re
import urllib.parse
import os
import time
from urllib.parse import urlparse, parse_qs
from typing import Optional, List
import math

def parse_current_page(web):
    result_container = web.ele('@id=resultsContainer')
    if result_container is None:
        print('no result container found')
        return {}

    current_page_info = []
    for item in result_container.eles('tag=search-result-item'):
        tree = HTMLParser(item.html)

        title_node = tree.css_first('h3 > raw-html > span')
        title = title_node.text(strip=True) if title_node else "Not found"

        # --- Patent Number (handles multiple formats) ---
        # First, try the format where the number is in a link (first example)
        patent_number_node = tree.css_first('a.pdfLink span')
        if not patent_number_node:
            # If not found, try the format where it's in a plain span (second example)
            patent_number_node = tree.css_first('h4.metadata > span.bullet-before > span')
        patent_number = patent_number_node.text(strip=True) if patent_number_node else "Not found"

        # --- Countries (handles absence gracefully) ---
        # This will return an empty list if no 'active' country spans are found
        countries = [node.text(strip=True) for node in tree.css('h4.metadata span.active')]

        # --- Inventor and Assignee (selector appears consistent) ---
        people_orgs = tree.css('h4.metadata > span > span > raw-html')
        inventor = people_orgs[0].text(strip=True) if len(people_orgs) > 0 else "Not found"
        assignee = people_orgs[1].text(strip=True) if len(people_orgs) > 1 else "Not found"

        # --- Dates (selector appears consistent) ---
        dates_dict = {}
        dates_node = tree.css_first('h4.dates')
        if dates_node:
            dates_text = dates_node.text(strip=True)
            dates_list = [d.strip() for d in dates_text.split('•')]
            for item in dates_list:
                # Ensure the split results in exactly two parts to avoid errors
                if ' ' in item:
                    key, value = item.split(' ', 1)
                    dates_dict[key] = value

        # --- Abstract (using a more robust sibling selector '~') ---
        # The '~' selector finds a sibling anywhere after the element, not just immediately after
        abstract_node = tree.css_first('h4.dates ~ raw-html > span')
        abstract = abstract_node.text(strip=True) if abstract_node else "Not found"

        # --- Compile results into a dictionary ---
        patent_info = {
            "title": title,
            "patent_number": patent_number,
            "countries": countries,
            "inventor": inventor,
            "assignee": assignee,
            "dates": dates_dict,
            "abstract": abstract
        }
        current_page_info.append(patent_info)
    return current_page_info



def get_query_param(url: str, key: str) -> Optional[List[str]]:
    """
    从给定的 URL 中解析并获取指定查询参数的值。

    Args:
        url (str): 需要解析的完整 URL 字符串。
        key (str): 需要获取其值的查询参数的键（key）。

    Returns:
        Optional[List[str]]: 找到的参数值的列表。
                               如果 URL 中有多个同名参数，列表中会包含所有值。
                               如果没有找到对应的参数，则返回 None。
                               如果参数存在但没有值（如 '...&key=&...'），则返回一个包含空字符串的列表 ['']。
    """
    try:
        # 解析 URL
        parsed_url = urlparse(url)
        
        # 解析查询字符串为字典
        # parse_qs 的值总是一个列表，以处理同名参数的情况
        query_params = parse_qs(parsed_url.query)
        
        # 从字典中获取指定 key 的值
        # .get() 方法在 key 不存在时返回 None，避免了 KeyError
        return query_params.get(key)
    except Exception as e:
        print(f"解析 URL 时出错: {e}")
        return None

def get_first_query_param(url: str, key:str) -> Optional[str]:
    """
    获取指定查询参数的第一个值。

    这在大多数情况下很方便，因为通常一个键只有一个值。

    Args:
        url (str): 需要解析的完整 URL 字符串。
        key (str): 需要获取其值的查询参数的键（key）。

    Returns:
        Optional[str]: 找到的第一个参数值。
                       如果未找到或参数值为空，则返回 None。
    """
    values = get_query_param(url, key)
    if values:
        return values[0]
    return None


def crawl_google_patents(ipc_code, start_date, end_date):
    query = f'q={ipc_code}&num=100&before=publication:{start_date}&after=publication:{end_date}&sort=new'
    url = f'https://patents.google.com/?{query}'
    print(url)
    options = ChromiumOptions().headless()
    web = ChromiumPage(options)
    web.get(url)
    web.wait.load_start()

    text_content = web.ele('@id=numResultsLabel').text
    match = re.search(r'\d+', text_content)
    if match:
        total_num_page = math.ceil(int(match.group(0)) / 100)
    else:
        print(f'failed to get total number of pages')
        return

    # all_infos.append(first_page_content)
    first_page_content = parse_current_page(web)
    with open(f'google_patents_s/google_patents_s_{start_date}_{end_date}_0.json', 'w') as f:
        json.dump(first_page_content, f, ensure_ascii=False)

    for page in range(total_num_page):
        next_page_url = web.ele('@id=link')
        next_page_url.hover()
        time.sleep(2)
        peid = get_first_query_param(next_page_url.link, 'peid')
        new_url = f'{url}&peid={peid}&page={page+1}'
        print(new_url)
        web.get(new_url)
        web.wait.load_start()
        # cookies = {cookie.get("name", ""): cookie.get("value", " ") for cookie in web.cookies()}
        # user_agent = web.user_agent
        # current_page_info, _ = fetch_current_page(query, peid, page+1, cookies, user_agent)
        current_page_info = parse_current_page(web)
    
        with open(f'google_patents_s/google_patents_s_{start_date}_{end_date}_{page+1}.json', 'w') as f:
            json.dump(current_page_info, f, ensure_ascii=False)

def main():
    os.makedirs('google_patents_s', exist_ok=True)
    today = datetime.now().strftime("%Y%m%d")
    yesterday = (datetime.now() - timedelta(days=20)).strftime("%Y%m%d")

    encoded_query = urllib.parse.quote('(A61K) CPC=(A61K38/00) OR CPC=(A61K39/00)')
    crawl_google_patents(encoded_query, today, yesterday)


def crawl_full_page():
    url = 'https://patents.google.com/patent/JPWO2023010098A5/en?q=(SCLC)&before=priority:20250805&after=priority:20250101&num=50&oq=SCLC+before:priority:20250805+after:priority:20250101&sort=new'
    web = ChromiumPage()
    web.get(url)
    web.wait.load_start()


if __name__ == "__main__":
    #main()
    crawl_full_page()
