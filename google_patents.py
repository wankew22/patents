import requests
from pathlib import Path
from datetime import datetime, timedelta
import time
import random
from DrissionPage import ChromiumOptions, ChromiumPage

def get_cookies():
    options = ChromiumOptions().headless()
    # options.set_argument("--auto-open-devtools-for-tabs")
    web = ChromiumPage(options)
    url = 'https://patents.google.com/?q=(A61K+OR+A61P)&before=priority:20250805&after=priority:20250701&sort=new&page=1'
    listen_url = 'https://patents.google.com/xhr/query'
    web.listen.start(listen_url)
    web.get(url)
    web.wait.load_start()
    print('page load finished')
    headers = {}
    for package in web.listen.steps():
        print(package.request.headers)
        headers = package.request.headers
        break

    cookies = {cookie.get("name", ""): cookie.get("value", " ") for cookie in web.cookies()}
    user_agent = web.user_agent
    print(cookies, user_agent)
    web.quit()
    return cookies, user_agent, headers



def fetch_today_publish():
    cookies, user_agent, headers = get_cookies()
    today = datetime.now().strftime("%Y%m%d")
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y%m%d")
    base_url = f"https://patents.google.com/xhr/query?url=q%3DCPC%253d%28A61K%29%2BOR%2BCPC%253d%28A61K35%252f00%29%2BOR%2BCPC%253d%28A61K36%252f00%29%2BOR%2BCPC%253d%28A61K38%252f00%29%2BOR%2BCPC%253d%28A61K39%252f00%29%2BOR%2BCPC%253d%28A61K40%252f00%29%2BOR%2BCPC%253d%28A61K45%252f00%29%2BOR%2BCPC%253d%28A61K47%252f00%29%2BOR%2BCPC%253d%28A61K48%252f00%29%2BOR%2BCPC%253d%28A61K49%252f00%29%2BOR%2BCPC%253d%28A61K50%252f00%29%2BOR%2BCPC%253d%28A61K51%252f00%29%2BOR%2BCPC%253d%28A61K101%252f00%29%2BOR%2BCPC%253d%28A61K103%252f00%29%2BOR%2BCPC%253d%28A61K125%252f00%29%2BOR%2BCPC%253d%28A61K127%252f00%29%2BOR%2BCPC%253d%28A61K129%252f00%29%2BOR%2BCPC%253d%28A61K131%252f00%29%2BOR%2BCPC%253d%28A61K133%252f00%29%2BOR%2BCPC%253d%28A61K135%252f00%29%2BOR%2BCPC%253d%28A61P%29%2BOR%2BCPC%253d%28A61P1%252f00%29%2BOR%2BCPC%253d%28A61P3%252f00%29%2BOR%2BCPC%253d%28A61P5%252f00%29%2BOR%2BCPC%253d%28A61P7%252f00%29%2BOR%2BCPC%253d%28A61P9%252f00%29%2BOR%2BCPC%253d%28A61P11%252f00%29%2BOR%2BCPC%253d%28A61P13%252f00%29%2BOR%2BCPC%253d%28A61P15%252f00%29%2BOR%2BCPC%253d%28A61P17%252f00%29%2BOR%2BCPC%253d%28A61P19%252f00%29%2BOR%2BCPC%253d%28A61P21%252f00%29%2BOR%2BCPC%253d%28A61P23%252f00%29%2BOR%2BCPC%253d%28A61P25%252f00%29%2BOR%2BCPC%253d%28A61P27%252f00%29%2BOR%2BCPC%253d%28A61P29%252f00%29%2BOR%2BCPC%253d%28A61P31%252f00%29%2BOR%2BCPC%253d%28A61P33%252f00%29%2BOR%2BCPC%253d%28A61P37%252f00%29%2BOR%2BCPC%253d%28A61P39%252f00%29%2BOR%2BCPC%253d%28A61P41%252f00%29%2BOR%2BCPC%253d%28A61P43%252f00%29%26before%3Dpriority%3A20250802%26after%3Dpriority%3A20250101%26oq%3DCPC%253d%28A61K%29%2BOR%2BCPC%253d%28A61K35%252f00%29%2BOR%2BCPC%253d%28A61K36%252f00%29%2BOR%2BCPC%253d%28A61K38%252f00%29%2BOR%2BCPC%253d%28A61K39%252f00%29%2BOR%2BCPC%253d%28A61K40%252f00%29%2BOR%2BCPC%253d%28A61K45%252f00%29%2BOR%2BCPC%253d%28A61K47%252f00%29%2BOR%2BCPC%253d%28A61K48%252f00%29%2BOR%2BCPC%253d%28A61K49%252f00%29%2BOR%2BCPC%253d%28A61K50%252f00%29%2BOR%2BCPC%253d%28A61K51%252f00%29%2BOR%2BCPC%253d%28A61K101%252f00%29%2BOR%2BCPC%253d%28A61K103%252f00%29%2BOR%2BCPC%253d%28A61K125%252f00%29%2BOR%2BCPC%253d%28A61K127%252f00%29%2BOR%2BCPC%253d%28A61K129%252f00%29%2BOR%2BCPC%253d%28A61K131%252f00%29%2BOR%2BCPC%253d%28A61K133%252f00%29%2BOR%2BCPC%253d%28A61K135%252f00%29%2BOR%2BCPC%253d%28A61P%29%2BOR%2BCPC%253d%28A61P1%252f00%29%2BOR%2BCPC%253d%28A61P3%252f00%29%2BOR%2BCPC%253d%28A61P5%252f00%29%2BOR%2BCPC%253d%28A61P7%252f00%29%2BOR%2BCPC%253d%28A61P9%252f00%29%2BOR%2BCPC%253d%28A61P11%252f00%29%2BOR%2BCPC%253d%28A61P13%252f00%29%2BOR%2BCPC%253d%28A61P15%252f00%29%2BOR%2BCPC%253d%28A61P17%252f00%29%2BOR%2BCPC%253d%28A61P19%252f00%29%2BOR%2BCPC%253d%28A61P21%252f00%29%2BOR%2BCPC%253d%28A61P23%252f00%29%2BOR%2BCPC%253d%28A61P25%252f00%29%2BOR%2BCPC%253d%28A61P27%252f00%29%2BOR%2BCPC%253d%28A61P29%252f00%29%2BOR%2BCPC%253d%28A61P31%252f00%29%2BOR%2BCPC%253d%28A61P33%252f00%29%2BOR%2BCPC%253d%28A61P37%252f00%29%2BOR%2BCPC%253d%28A61P39%252f00%29%2BOR%2BCPC%253d%28A61P41%252f00%29%2BOR%2BCPC%253d%28A61P43%252f00%29%2B%2Bbefore%3Apriority%3A{today}%2Bafter%3Apriority%3A{yesterday}%26sort%3Dnew&exp=&tags="
    proxies = { 
        "http": "http://127.0.0.1:7890",
        "https": "http://127.0.0.1:7890",
    }

    new_headers = {
        "User-Agent": user_agent,
    }
    response = requests.get(base_url, proxies=proxies, headers=new_headers, cookies=cookies)
    if response.status_code != 200:
        print(f'failed to fetch google patents, exit')
        return
    
    resp = response.json()
    total_num_pages = resp.get('results', {}).get('total_num_pages', 0)
    print(f"Total number of pages: {total_num_pages}")
    with open(f"google_patents/result_{yesterday}_{today}.json", "w") as f:
        f.write(response.text)

    for page in range(5):
        print(f'start processing page {page+1} / {total_num_pages}')
        url = f'{base_url}&page={page+1}'
        response = requests.get(url, proxies=proxies, headers=new_headers, cookies=cookies)
        if response.status_code != 200:
            print(f'failed to fetch google patents, try to get new cookies')
            cookies, user_agent, headers = get_cookies()
            continue
        print(f'{page+1} fetched')
        resp = response.json()
        total_num_pages = resp.get('results', {}).get('total_num_pages', 0)
        with open(f"google_patents/result_{yesterday}_{today}_{page+1}.json", "w") as f:
            f.write(response.text)
        time.sleep(random.randint(3, 5))

if __name__ == "__main__":
    Path("google_patents").mkdir(parents=True, exist_ok=True)
    fetch_today_publish()
