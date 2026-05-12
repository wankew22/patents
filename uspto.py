import requests
import json
import time
import random

from DrissionPage import ChromiumOptions, ChromiumPage

def get_cookies():
    options = ChromiumOptions().headless()
    # options.set_argument("--auto-open-devtools-for-tabs")
    web = ChromiumPage(options)
    url = 'https://ppubs.uspto.gov/pubwebapp/static/pages/ppubsbasic.html'
    listen_url = 'https://ppubs.uspto.gov/api/searches/generic'
    web.listen.start(listen_url)
    web.get(url)
    web.wait.load_start()
    input_ele = web.ele('@id=quickLookupTextInput').input('A61K')
    search_btn = web.ele('@id=quickLookupSearchBtn').click()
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


def fetch_uspto_patents():
    cookies, user_agent, headers = get_cookies()
    url = 'https://ppubs.uspto.gov/api/searches/generic'

    headers = {
        'user-agent': user_agent,
        'x-access-token': headers.get('x-access-token'),
    }

    payload = {
        "cursorMarker": "*",
        "databaseFilters": [
            {"databaseName": "USPAT"},
            {"databaseName": "US-PGPUB"},
            {"databaseName": "USOCR"}
        ],
        "fields": [
            "documentId",
            "patentNumber",
            "title",
            "datePublished",
            "inventors",
            "pageCount",
            "type"
        ],
        "op": "OR",
        "pageSize": 50,
        "q": "A61K",
        "searchType": 0,
        "sort": "date_publ desc"
    }

    results = []
    response_data = None
    for i in range(2):
        print(f'start fetching page {i+1}')
        try:
            response = requests.post(url, headers=headers, cookies=cookies, json=payload)
            response.raise_for_status()

            response_data = response.json()
            results.append(response_data)

        except requests.exceptions.HTTPError as http_err:
            print(f"HTTP error occurred: {http_err}")
            print(f"Response content: {response.text}")
        except requests.exceptions.RequestException as err:
            print(f"An error occurred: {err}")

        if not response_data:
            print('no response data, exit')
            break
        
        cursorMarker = response_data['cursorMarker']
        if not cursorMarker:
            print("no next page found, finished ")
            break
        
        payload['cursorMarker'] = cursorMarker
        time.sleep(random.randint(1, 3))

    with open('uspto_results2.json', 'w') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    fetch_uspto_patents()
