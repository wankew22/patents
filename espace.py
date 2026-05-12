import requests
from urllib.parse import quote
from requests.packages.urllib3.exceptions import InsecureRequestWarning
requests.packages.urllib3.disable_warnings(InsecureRequestWarning) #disable urllib HTTP warning

from DrissionPage import ChromiumOptions, ChromiumPage

def get_cookies():
    options = ChromiumOptions()
    # options.set_argument("--auto-open-devtools-for-tabs")
    web = ChromiumPage(options)
    url = 'https://worldwide.espacenet.com/patent/search?q=cpc%3DA61'
    listen_url = 'https://worldwide.espacenet.com/3.2/rest-services/search'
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


def get_espacenet_title_field(patent_number: str) -> str:
    """
    根据专利号的国家代码，生成对应的 Espacenet 标题字段名。

    例如：
    - 'FR12345' -> 'publications.ti_fr'
    - 'CN1023456B' -> 'publications.ti_zh'
    - 'US20240123A1' -> 'publications.ti_en'
    - 'XX123' (未知代码) -> 'publications.ti_en' (默认)

    Args:
        patent_number: 完整的专利号字符串。

    Returns:
        一个字符串，表示 Espacenet API 中对应的标题字段名。
    """
    if not isinstance(patent_number, str) or len(patent_number) < 2:
        # 对于无效输入，返回默认的英文字段
        return 'publications.ti_en'

    # 提取前两位的国家代码，并转为大写以实现不区分大小写的匹配
    country_code = patent_number[:2].upper()

    # 国家代码到语言代码的映射字典
    # 这个列表可以根据您的需求继续扩充
    country_to_lang_map = {
        'FR': 'fr',  # 法国 -> 法语
        'CN': 'zh',  # 中国 -> 中文 (zhōngwén)
        'DE': 'de',  # 德国 -> 德语
        'AT': 'de',
        'DE': 'de',
        'CH': 'de',
        'JP': 'ja',  # 日本 -> 日语
        'KR': 'ko',  # 韩国 -> 韩语
        'US': 'en',  # 美国 -> 英语
        'GB': 'en',  # 英国 -> 英语
        'EP': 'en',  # 欧洲专利局 -> 通常默认为英语
        'WO': 'en',  # PCT国际申请 -> 通常默认为英语
        'ES': 'es',  # 西班牙 -> 西班牙语
        'RU': 'ru',  # 俄罗斯 -> 俄语
        'TW': 'zh',  # 中国台湾 -> 中文
    }

    # 使用 .get() 方法查找语言代码，如果未找到，则默认返回 'en'
    lang_code = country_to_lang_map.get(country_code, 'en')

    # 使用 f-string 构建并返回最终的字段名
    return f'publications.ti_{lang_code}'


def sendRequest(cookies, user_agent, headers, query):
    q = quote(query, safe='')

    page_size = 50
    # data = {"query":{"fields":["publications.ti_*","publications.abs_*","publications.pn_docdb","publications.pd","publications.in_patents","publications.inc_patents","publications.pa_patents","publications.pac_patents","publications.pr_docdb","publications.app_fdate.untouched","oprid_full.untouched","opubd_full.untouched","publications.ipc_ic","publications.ipc_icci","publications.ipc_iccn","publications.ipc_icai","publications.ipc_ican","publications.ci_cpci","publications.ca_cpci","publications.cl_cpci","biblio:pa;in;in_patents;pa_patents;inc_patents;pac_patents;in_orig_patents;pa_orig_patents;in_unstd_patents;pa_unstd_patents;pd;pn_docdb;allKindCodes;"],"from":20,"size":20,"highlighting":[{"field":"publications.ti_en","fragment_words_number":20,"number_of_fragments":3,"hits_only":True},{"field":"publications.abs_en","fragment_words_number":20,"number_of_fragments":3,"hits_only":True},{"field":"publications.ti_de","fragment_words_number":20,"number_of_fragments":3,"hits_only":True},{"field":"publications.abs_de","fragment_words_number":20,"number_of_fragments":3,"hits_only":True},{"field":"publications.ti_fr","fragment_words_number":20,"number_of_fragments":3,"hits_only":True},{"field":"publications.abs_fr","fragment_words_number":20,"number_of_fragments":3,"hits_only":True},{"field":"publications.pn_docdb","fragment_words_number":20,"number_of_fragments":3,"hits_only":True},{"field":"publications.pa_patents","fragment_words_number":20,"number_of_fragments":3,"hits_only":True}]},"filters":{"publications.patent":[{"value":["True"]}]},"widgets":{}}
    data = {"query":{"fields":["publications.ti_*","publications.abs_*","publications.pn_docdb","publications.pd","publications.in_patents","publications.inc_patents","publications.pa_patents","publications.pac_patents","publications.pr_docdb","publications.app_fdate.untouched","oprid_full.untouched","opubd_full.untouched","publications.ipc_ic","publications.ipc_icci","publications.ipc_iccn","publications.ipc_icai","publications.ipc_ican","publications.ci_cpci","publications.ca_cpci","publications.cl_cpci","biblio:pa;in;in_patents;pa_patents;inc_patents;pac_patents;in_orig_patents;pa_orig_patents;in_unstd_patents;pa_unstd_patents;pd;pn_docdb;allKindCodes;"],"from":0,"size":20,"highlighting":[{"field":"publications.ti_en","fragment_words_number":20,"number_of_fragments":3,"hits_only":True},{"field":"publications.abs_en","fragment_words_number":20,"number_of_fragments":3,"hits_only":True},{"field":"publications.ti_de","fragment_words_number":20,"number_of_fragments":3,"hits_only":True},{"field":"publications.abs_de","fragment_words_number":20,"number_of_fragments":3,"hits_only":True},{"field":"publications.ti_fr","fragment_words_number":20,"number_of_fragments":3,"hits_only":True},{"field":"publications.abs_fr","fragment_words_number":20,"number_of_fragments":3,"hits_only":True},{"field":"publications.pn_docdb","fragment_words_number":20,"number_of_fragments":3,"hits_only":True},{"field":"publications.pa_patents","fragment_words_number":20,"number_of_fragments":3,"hits_only":True}],"sort":{"field":"opubd_full","order":"desc"}},"filters":{"publications.patent":[{"value":["true"]}]},"widgets":{}}
    for i in range(1):
        start = 0 + i*page_size
        data['query']['from'] = start
        data['query']['size'] = page_size
        print(data)
        new_headers = {
            'User-Agent': user_agent,
            'Epo-Trace-Id': headers.get('Epo-Trace-Id'),
            'Referer': headers.get('Referer'),
        }
        url = f"https://worldwide.espacenet.com/3.2/rest-services/search?lang=en%2Cde%2Cfr&q={q}&qlang=cql&"
        print(url)
        resp = requests.post(url, headers=new_headers, json=data, cookies=cookies, verify=False)
        if resp.status_code != 200:
            print(resp.text)
            try:
                cookies, user_agent, headers = get_cookies()
            except Exception as e:
                print(e)
                return
            continue
        main_data = resp.json()['hits']
        for n, i in enumerate(main_data):
            try:
                title_country = get_espacenet_title_field(i['hits'][0]['fields']['publications.pn_docdb'][0])
                pub_num = i['hits'][0]['fields']['publications.pn_docdb'][0]
                pub_name = i['hits'][0]['fields'][title_country][0]
                pub_date = i['hits'][0]['fields']['publications.pd'][0]
                family_num = i['familyNumber']
                pub_url = f"https://worldwide.espacenet.com/patent/search/family/{family_num}/publication/{pub_num}?q={q}"
                print(f"================\nPublication No: {n+1}\nPublication Title:  {pub_name}\nPublication URL: {pub_url}\nPublication Date: {pub_date}\nCountry: {title_country}")
            except Exception as e:
                print(i)
                print(e)
                pass

if __name__ == "__main__":
    cookies, user_agent, headers = get_cookies()
    sendRequest(cookies, user_agent, headers, 'cpc=A61') # your query which fetches the data
