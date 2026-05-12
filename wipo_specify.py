import time
from DrissionPage import ChromiumPage, ChromiumOptions
from selectolax.parser import HTMLParser


def parse_patent_table(html):
    """
    使用 selectolax 解析专利信息表。
    """
    tree = HTMLParser(html)
    results = []

    # 选择tbody中的每一个tr作为一行
    rows = tree.css('tbody > tr')

    for row in rows:
        data = {}

        # --- 提取 ptitle, pid, 和 purl ---
        # 尝试查找包含链接的节点
        link_node = row.css_first('div.ps-patent-result--title a')
        if link_node:
            # 提取专利号
            pid_node = link_node.css_first('span.ps-patent-result--title--patent-number')
            data['pid'] = pid_node.text(strip=True) if pid_node else None
            
            # 提取链接
            data['purl'] = link_node.attributes.get('href')

            # 提取标题
            ptitle_node = row.css_first('span.ps-patent-result--title--title')
            ptitle_text = ptitle_node.text(strip=True) if ptitle_node else ""
            data['ptitle'] = ptitle_text if ptitle_text else None

        else:
            # 如果没有链接，直接从标题区提取专利号
            pid_node = row.css_first('span.ps-patent-result--title--patent-number')
            data['pid'] = pid_node.text(strip=True) if pid_node else None
            data['purl'] = None
            data['ptitle'] = None

        # --- 提取其他字段 ---
        # 查找所有包含标签和值的字段
        fields = row.css('span.ps-field')
        for field in fields:
            label_node = field.css_first('span.ps-field--label')
            value_node = field.css_first('span.ps-field--value')

            if label_node and value_node:
                # 清理并获取文本
                key = label_node.text(strip=True)
                value = value_node.text(strip=True)
                # 将清理后的键值对存入字典
                if key:
                    data[key] = value

        results.append(data)

    return results

options = ChromiumOptions()
web = ChromiumPage(options)

# web.get("https://patentscope.wipo.int/search/en/detail.jsf?docId=CO460478654&_cid=P21-ME9AMB-25445-2")
web.get("https://patentscope.wipo.int/search/en/detail.jsf?docId=US463440284")
time.sleep(5)
# first_form = web.ele('@id=detailMainForm:MyTabViewId')
# a_elements = first_form.eles('xpath://li[@role="tab"]/a')

# for a_tag in a_elements:
#     href = a_tag.attr('href')
#     print(f"通过 XPath 找到的 href: {href}")
#     #a_tag.click()

print("正在等待 '.ps-field' 元素加载...")
try:
    web.wait.ele_displayed('.ps-field', timeout=10)
    print("关键元素已加载，开始提取数据。")
except Exception as e:
    print(f"等待超时：在15秒内未能找到 '.ps-field' 元素。页面可能未正确加载。错误: {e}")
    # 在这里可以加入保存页面源码或截图的调试代码
    web.save(path='debug_screenshot.png')
    with open('debug_page.html', 'w', encoding='utf-8') as f:
        f.write(page.html)
    # 退出程序或进行其他处理
    exit()

patent_data = {}
biblio_container = web.ele('.ps-biblio-data')

with open('raw_content.html', 'w') as f:
    f.write(biblio_container.html)

if biblio_container:
    print('get biblio data')
    # Check for and click the "View more" button before extraction
    # Using a text-based search for robustness
    view_more_button = biblio_container.ele('text:View more classifications')
    if view_more_button:
        print("Found 'View more classifications' button. Clicking it...")
        view_more_button.click()
        # You can add a short wait here if needed, but DrissionPage often handles it well
        web.wait.load_start()

    # 使用selectolax解析HTML内容
    html_content = biblio_container.html
    parser = HTMLParser(html_content)
    
    # 查找所有ps-field元素
    fields = parser.css('.ps-field')
    print(f"使用selectolax找到 {len(fields)} 个字段")
    
    for field in fields:
        # 获取label元素
        label_ele = field.css_first('.ps-field--label')
        value_ele = field.css_first('.ps-field--value')
        
        if not label_ele or not value_ele:
            print(f"跳过字段：label_ele={label_ele is not None}, value_ele={value_ele is not None}")
            continue
        
        # 获取label文本，优先从trans-nc-detail-label获取
        label_inner = label_ele.css_first('.trans-nc-detail-label')
        if label_inner:
            label = label_inner.text().strip()
        else:
            # 如果没有trans-nc-detail-label，直接获取label元素的文本
            label = label_ele.text().strip()
        
        # Handle special cases for fields with multiple values or complex structures
        if 'IPC' in label or 'Related patent documents' in label:
            # Find all links within the value element and get their text
            items = value_ele.css('a')
            value = [item.text().strip() for item in items if item.text().strip()]
        else:
            # For all other fields, get the combined text
            value = value_ele.text().strip()
        
        patent_data[label] = value


patent_family_tab = web.ele('Patent Family')
if patent_family_tab:
    patent_family_tab.click()
    web.wait.load_start()

    b_table = web.ele('.b-table')
    print(parse_patent_table(b_table.html))


documents_tab = web.ele('Documents')
if not documents_tab:
    print('Not found Documents tab')
else:
    documents_tab.click()
    web.wait.load_start()

    pub_table = web.ele('Published International Application').next()
    if pub_table:
        # download_link = pub_table.ele('.ps-downloadables')
        table_tree = HTMLParser(pub_table.html)
        pdf_link_node = table_tree.css_first("tr > td:last-child a.ps-downloadables")

        if pdf_link_node:
            pdf_url = pdf_link_node.attributes.get('href')
            print(f"✅ PDF Download URL: {pdf_url}")
        else:
            print("❌ PDF download link not found.")



print(patent_data)
web.close()

