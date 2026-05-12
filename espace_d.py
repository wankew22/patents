from DrissionPage import ChromiumPage, ChromiumOptions
import time

co = ChromiumOptions()
co.set_argument('--start-maximized')
web = ChromiumPage(co)

web.get('https://worldwide.espacenet.com/patent/search?q=cpc%20%3D%20%22A61K%22%20OR%20cpc%20%3D%20%22A61P%22')
web.ele('@id=mui-component-select-Sort by').click()
web.ele('@data-value=earliest-publication-date-desc').click()
web.wait.load_start()

articles = web.eles('tag:article')
print(len(articles))

articles_parent = web.ele('@data-qa=result_resultList').parent()
for i, article in enumerate(articles):
    print(f'processing article {i+1} of {len(articles)}')
    print(article.html)
    try:
        article.click()
        web.wait.load_start()
        
        patentFamily_tab = web.ele('@data-qa=patentFamilyTab_resultDescription')
        print(patentFamily_tab.html)
        if patentFamily_tab:
            patentFamily_tab.click()
            web.wait.load_start()
            tables = web.eles('@role=tabs-wrapper')
            print(len(tables))
            if len(tables) > 1:
                inner_table = tables[1]
                print(inner_table.html)
            else:
                print('no inner table')
            time.sleep(3)
    except Exception as e:
        print(e)
    if i == 5:
        break
    time.sleep(3)

# print(articles.html)
# articles.scroll.to_bottom()
# time.sleep(5)
# articles = web.eles('tag:article')
# print(len(articles))

