import requests
from lxml import etree
from time import sleep
import csv

headers = {
    'USER-AGENT':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'COOKIE':'SECKEY_ABVK=s1XlH7HIqu5z5Xl8jKMal9fhJK2kpFlhNEVXpmTKIns%3D; BMAP_SECKEY=MFE63XkhW_LaDjGNhUCQBsbJEpQzAE5xwczJvGElekZmLATBrsj7VhEC8RC4lup2QNKTmt3TeQ_SQO4DS1nhpB5V1GhWr__RUYKiM3eE7p-ltFUVYOkrJrBZoci0mjtNT9qz21Puon6s3E9rY5YzDjNmIUSrb0dfWcdcYQnoU1ir-jzclhTV_fDfQwMiOEaedCvuLfja41c9wfCLEVWXDN40DdQsroDn3Kbrq2BUJoo; lianjia_uuid=1444e1b8-f2ff-4e23-98e2-241d665d8e1e; crosSdkDT2019DeviceId=ld7978--g4wuqq-uwjjvnjhdfkf6ne-kclhxm4m2; lfrc_=d50f6c80-a438-4619-a9ce-1278e25f47a5; sensorsdata2015jssdkcross=%7B%22distinct_id%22%3A%22197bb89ac4164-0c980a7b9f490b8-4c657b58-1327104-197bb89ac42172f%22%2C%22%24device_id%22%3A%22197bb89ac4164-0c980a7b9f490b8-4c657b58-1327104-197bb89ac42172f%22%2C%22props%22%3A%7B%7D%7D; select_city=110000; lianjia_ssid=50ea181b-59b8-47b6-a9b4-24643789e977; login_ucid=2000000528522094; lianjia_token=2.00130edcc349152a4102a3f5f26bf0a4a4; lianjia_token_secure=2.00130edcc349152a4102a3f5f26bf0a4a4; security_ticket=IE0J1lD81kHZXLr8ATJ2ghRjZ3bSeSVYorprjGMxG/OyQXVMB1OKHAT821Q/QNCWUQix7/xjoRc3qv2bWEIjxJ2hgXWRqllShwBOpnJiY4H5p7JDtb50GJegeEKhtu7696484mOYr+vDgaG9x1uhdv7zw8xwnLVdTUIp+RnSdXQ=; Hm_lvt_46bf127ac9b856df503ec2dbf942b67e=1773546903; HMACCOUNT=05405C4238344724; _jzqc=1; _jzqckmp=1; _qzjc=1; _ga=GA1.2.638990067.1773546925; _gid=GA1.2.598230085.1773546925; hip=E0rQwz0fCCK6kBR7hlPvOraPV8XISCyxAIe__L-yTmJTyNYVTChQzvMxG8BvkHN6th95QvBjC1M1ZvHgZepJzQVAUGb1aSfmbAHQ3nMitg0cGcy8l6cxY3WLIBQX4OD2rma7tjDU9jcaK5HPjnd1slUrr6K5UIdOEjbPs7Wdl7WjsmqE4Th2ZqV63pGhbKCfxsy0HA3Nh1wl4rf9SAbCWFEqgwxg6VamshJGrIPC2kbyLe7eYoYT1-jKD4iQqU787skZ6H8s6MH0fMma-HMHCZk24HdKICOnoy6PEGyMUqbjO5rA; _jzqa=1.2555882805562137600.1751198051.1773546903.1773557428.3; _jzqx=1.1773546903.1773557428.1.jzqsr=hip%2Elianjia%2Ecom|jzqct=/.-; _qzja=1.1441713602.1751198051193.1773546903032.1773557427719.1773546922859.1773557427719.0.0.0.6.3; _qzjto=4.2.0; Hm_lpvt_46bf127ac9b856df503ec2dbf942b67e=1773557428; _jzqb=1.1.10.1773557428.1; _qzjb=1.1773557427719.1.0.0.0; srcid=eyJ0Ijoie1wiZGF0YVwiOlwiNDcwMzMxNTEyODhlZjA5ZjIyMTkyM2E0YWMwMWE3MjJlZDNlYzQ1ZmQ1NzA3ZjgzNjVjMWM4ZmU2ZWIzZDA3ZDk2N2M1MTk5MGI4ZjYwMTJmNWY4ZGNlODJlMzkyMWIyN2EyZjA1MGRmZDc1NmY1OGFlMGE3MjQxOTU3NTBkNzdhZjdjNjNkNGYwZjY4ZDE4NDEzNmU4YmFiYmY3NGU3NzY5ZjA3ZDc1ZThhZDRkZGE1NWJhNjhiNTAwNjdlYmYwZDEwOGUzMzM1NmQ0YzQzMTZmNTQyMzRhZjhhN2Q3ZjYzYzI0ODJmMjZkNzhjZmY2YWYxNDQwYzNiOGEzODJiOVwiLFwia2V5X2lkXCI6XCIxXCIsXCJzaWduXCI6XCI0NDk5NWQ1Y1wifSIsInIiOiJodHRwczovL2JqLmxpYW5qaWEuY29tL2Vyc2hvdWZhbmcvZG9uZ2NoZW5ncXUzL3BnMi8iLCJvcyI6IndlYiIsInYiOiIwLjEifQ==; _gat=1; _gat_past=1; _gat_global=1; _gat_new_global=1; _gat_dianpu_agent=1; _ga_KJTRWRHDL1=GS2.2.s1773557439$o2$g0$t1773557439$j60$l0$h0; _ga_QJN1VP0CMS=GS2.2.s1773557439$o2$g0$t1773557439$j60$l0$h0'
}

file = open('链家网_副本.csv', 'a', encoding='utf-8', newline='')
writer = csv.writer(file)
writer.writerow(['房源描述','位置','地区','布局','面积','朝向','装修情况','楼层','建造年份','类型','总计','单价'])

def crawl(initial_url, max_pages):
    contents = []
    for i in range(1, max_pages + 1):
        url = initial_url + '/pg' + str(i) + '/'
        try:
            page_text = requests.get(url = url, headers = headers).text
            response = etree.HTML(page_text)
            sell_list = response.xpath('//ul[@class="sellListContent"]//li')
            # 对30条li标签进行解析获取相应的房源信息
            for sell in sell_list:
                content = []
                # 获取房屋基本信息（包含布局、面积、朝向、装修、楼层、年份、类型）
                Houseinfo_list = sell.xpath('./div[1]/div[@class="address"]/div//text()')
                # 将获取到的文本列表拼接成一个字符串
                Houseinfo = "".join([x.strip() for x in Houseinfo_list if x.strip()])

                Description = sell.xpath('./div[1]/div[@class="title"]/a/text()')
                Description = Description[0] if Description else "未知"

                Location = sell.xpath('./div[1]/div[@class="flood"]//text()')
                Location_new = "".join([x.strip() for x in Location if len(x.strip()) > 0])

                Price = sell.xpath('./div[1]/div[@class="priceInfo"]/div[1]//text()')
                Price_new = "".join(Price) if Price else "0万"

                unitPrice = sell.xpath('./div[1]/div[@class="priceInfo"]/div[2]//text()')
                unitPrice = unitPrice[0] if unitPrice else "0元/平米"

                href = sell.xpath('./a[1]/@href')
                href = href[0] if href else ""

                # 解析Houseinfo字段，用 | 分隔获取各个属性
                house_parts = [part.strip() for part in Houseinfo.split('|')]

                # 根据链家网页结构，字段顺序为：布局 | 面积 | 朝向 | 装修 | 楼层 | 年份 | 类型
                Layout = house_parts[0] if len(house_parts) > 0 else "未知"
                Size = house_parts[1] if len(house_parts) > 1 else "未知"
                Direction = house_parts[2] if len(house_parts) > 2 else "未知"
                Renovation = house_parts[3] if len(house_parts) > 3 else "未知"
                Floorinfo = house_parts[4] if len(house_parts) > 4 else "未知"
                Year = house_parts[5] if len(house_parts) > 5 else "未知"
                Type = house_parts[6] if len(house_parts) > 6 else "未知"

                # 从Location中提取地区（格式如"延庆 - 其他"，提取第一部分）
                location_parts = Location_new.split('-')
                Region = location_parts[0].strip() if len(location_parts) > 0 else "未知"

                content.append(Description)
                content.append(Location_new)
                content.append(Region)
                content.append(Layout)
                content.append(Size)
                content.append(Direction)
                content.append(Renovation)
                content.append(Floorinfo)
                content.append(Year)
                content.append(Type)
                content.append(Price_new)
                content.append(unitPrice)
                contents.append(content)
            print(f'第{i}/{max_pages}页爬取成功，获取{len(sell_list)}条数据')
            sleep(5)
        except Exception as e:
            print(f'第{i}页爬取失败: {e}')
            continue
    return contents

# 定义地区列表（17个北京区县）
areas = [
    "dongchengqu3",      # 1. 东城
    "xichengqu3",        # 2. 西城
    "chaoyangqu5",       # 3. 朝阳
    "haidianqu",         # 4. 海淀
    "fengtaiqu",         # 5. 丰台
    "shijingshanqu",     # 6. 石景山
    "tongzhouqu1",       # 7. 通州
    "changpingqu",       # 8. 昌平
    "daxingqu",          # 9. 大兴
    "beijingjingjijishukaifaqu",  # 10. 北京经济技术开发区
    "shunyiqu",          # 11. 顺义
    "fangshanqu",        # 12. 房山
    "mentougouqu",       # 13. 门头沟
    "pingguqu",          # 14. 平谷
    "huairouqu",         # 15. 怀柔
    "miyunqu",           # 16. 密云
    "yanqingqu"          # 17. 延庆
]

# 定义每个地区对应的爬取页数
pages_list = [
    100,  # 东城
    100,  # 西城
    100,  # 朝阳
    100,  # 海淀
    100,  # 丰台
    97,   # 石景山
    100,  # 通州
    100,  # 昌平
    100,  # 大兴
    78,   # 北京经济技术开发区
    100,  # 顺义
    100,  # 房山
    51,   # 门头沟
    4,    # 平谷
    63,   # 怀柔
    100,  # 密云
    3     # 延庆
]

# 地区中文名称映射（用于日志显示）
area_names = {
    "dongchengqu3": "东城",
    "xichengqu3": "西城",
    "chaoyangqu5": "朝阳",
    "haidianqu": "海淀",
    "fengtaiqu": "丰台",
    "shijingshanqu": "石景山",
    "tongzhouqu1": "通州",
    "changpingqu": "昌平",
    "daxingqu": "大兴",
    "beijingjingjijishukaifaqu": "北京经济技术开发区",
    "shunyiqu": "顺义",
    "fangshanqu": "房山",
    "mentougouqu": "门头沟",
    "pingguqu": "平谷",
    "huairouqu": "怀柔",
    "miyunqu": "密云",
    "yanqingqu": "延庆"
}

print("=" * 60)
print("开始爬取链家网北京各区二手房数据")
print("=" * 60)

# 遍历每个地区和对应的页数
for idx, (area, pages) in enumerate(zip(areas, pages_list), 1):
    area_name = area_names.get(area, area)
    print(f"\n[{idx}/{len(areas)}] 开始爬取 {area_name} 地区，共 {pages} 页")
    initial_url = f"https://bj.lianjia.com/ershoufang/{area}"
    try:
        contents = crawl(initial_url, pages)
        writer.writerows(contents)
        print(f"✓ {area_name} 地区爬取完成，共获取 {len(contents)} 条数据")
    except Exception as e:
        print(f"✗ {area_name} 地区爬取失败: {e}")
        continue

print("\n" + "=" * 60)
print("所有地区数据爬取完成！")
print("=" * 60)

# 关闭文件
file.close()