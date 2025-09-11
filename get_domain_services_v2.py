#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from curl_cffi import requests
from bs4 import BeautifulSoup
import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
import warnings
warnings.filterwarnings('ignore')

# 域名列表
domains = """
ads.das-ai.com
ahdisk.dbappsecurity.com.cn
ahehr.dbappsecurity.com.cn
ahterminal.dbappsecurity.com.cn
aigate.dbappsecurity.com.cn
aiservice.dbappsecurity.com.cn
api.dbappsecurity.com.cn
asiangames.bountyteam.com
baoxianfengkong.dbappsecurity.com.cn
bbs.dbappsecurity.com.cn
bug.bountyteam.com
cid.das-security.cn
cminio.dbappsecurity.com.cn
dasos.dbappsecurity.com.cn
dasv.dbappsecurity.com.cn
dasvpn.flksec.com
digital.dbappsecurity.com.cn
download.dbappsecurity.com.cn
dtc.dbappsecurity.com.cn
ehrbiptest.dbappsecurity.com.cn
el-transfer.dbappsecurity.com.cn
eldownload.dbappsecurity.com.cn
elupload.dbappsecurity.com.cn
endpoint.dbappsecurity.com.cn
entry-test.dbappsecurity.com.cn
entry.dbappsecurity.com.cn
external-knowledge.dbappsecurity.com.cn
fim-track.dbappsecurity.com.cn
fisu.bountyteam.com
fwwb.dasctf.com
gongyi.dbappsecurity.com.cn
hoop.dbappsecurity.com.cn
hz.bountyteam.com
ics.dbappsecurity.com.cn
jiangsu.bountyteam.com
job.dbappsecurity.com.cn
jqr.dbappsecurity.com.cn
jqrapp.dbappsecurity.com.cn
jqrfile.dbappsecurity.com.cn
ltc-api.dbappsecurity.com.cn
ltc-app.dbappsecurity.com.cn
ltc-conn.dbappsecurity.com.cn
ltc-file.dbappsecurity.com.cn
ltc-gateway.dbappsecurity.com.cn
ltc-statistic.dbappsecurity.com.cn
ltc.dbappsecurity.com.cn
m-oa.dbappsecurity.com.cn
m-paas.dbappsecurity.com.cn
m-rdms-vm.dbappsecurity.com.cn
m1-paas.dbappsecurity.com.cn
mbbs.dbappsecurity.com.cn
mc.das-ai.com
mehr.dbappsecurity.com.cn
msrm.dbappsecurity.com.cn
new.das-ai.com
oaxsk.dbappsecurity.com.cn
partner.dbappsecurity.com.cn
sandbox.dbappsecurity.com.cn
scadata.dbappsecurity.com.cn
security.dbappsecurity.com.cn
service.dbappsecurity.com.cn
sgkxkj.dbappsecurity.com.cn
starmap.dbappsecurity.com.cn
sumap.dbappsecurity.com.cn
supportmbbs.dbappsecurity.com.cn
tee.dbappsecurity.com.cn
tplogin.bountyteam.com
vatapi.dbappsecurity.com.cn
wopm.dbappsecurity.com.cn
www.bountyteam.com
xhlj-cxs.dasctf.com
yayun.dbappsecurity.com.cn
ztypt.dbappsecurity.com.cn
"""

def get_service_info(domain):
    """获取域名的服务信息"""
    result = {
        'domain': domain,
        'title': None,
        'meta_description': None,
        'meta_keywords': None,
        'h1_text': None,
        'og_title': None,
        'og_site_name': None,
        'application_name': None,
        'server_header': None,
        'x_powered_by': None,
        'generator': None,
        'copyright': None,
        'company_name': None,
        'service_name': None,
        'status': None,
        'error': None
    }
    
    # 尝试HTTPS和HTTP
    for protocol in ['https', 'http']:
        url = f"{protocol}://{domain}"
        
        try:
            # 使用curl_cffi模拟Chrome浏览器
            response = requests.get(
                url, 
                timeout=15, 
                verify=False,
                allow_redirects=True,
                impersonate="chrome120"  # 模拟Chrome 120版本
            )
            
            result['status'] = response.status_code
            
            # 获取响应头信息
            headers = response.headers
            if 'Server' in headers:
                result['server_header'] = headers['Server']
            if 'X-Powered-By' in headers:
                result['x_powered_by'] = headers['X-Powered-By']
            
            # 自动检测并设置正确的编码
            content = response.content
            
            # 尝试从响应头获取编码
            content_type = headers.get('Content-Type', '')
            charset_match = re.search(r'charset=([^;]+)', content_type)
            
            if charset_match:
                encoding = charset_match.group(1).strip()
            else:
                # 尝试从HTML中检测编码
                encoding_match = re.search(br'<meta[^>]+charset=["\']?([^"\'>\s]+)', content[:1024])
                if encoding_match:
                    encoding = encoding_match.group(1).decode('ascii', errors='ignore')
                else:
                    # 默认使用UTF-8
                    encoding = 'utf-8'
            
            # 解码HTML内容
            try:
                html_content = content.decode(encoding)
            except:
                # 如果解码失败，尝试常见编码
                for enc in ['utf-8', 'gbk', 'gb2312', 'gb18030', 'big5', 'latin1']:
                    try:
                        html_content = content.decode(enc)
                        break
                    except:
                        continue
                else:
                    html_content = content.decode('utf-8', errors='ignore')
            
            # 解析HTML内容
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # 获取网页标题
            if soup.title:
                result['title'] = soup.title.string.strip() if soup.title.string else None
            
            # 获取meta标签信息
            meta_description = soup.find('meta', attrs={'name': 'description'})
            if meta_description:
                result['meta_description'] = meta_description.get('content', '').strip()
            
            meta_keywords = soup.find('meta', attrs={'name': 'keywords'})
            if meta_keywords:
                result['meta_keywords'] = meta_keywords.get('content', '').strip()
            
            meta_generator = soup.find('meta', attrs={'name': 'generator'})
            if meta_generator:
                result['generator'] = meta_generator.get('content', '').strip()
            
            meta_application = soup.find('meta', attrs={'name': 'application-name'})
            if meta_application:
                result['application_name'] = meta_application.get('content', '').strip()
            
            # 获取Open Graph信息
            og_title = soup.find('meta', attrs={'property': 'og:title'})
            if og_title:
                result['og_title'] = og_title.get('content', '').strip()
            
            og_site_name = soup.find('meta', attrs={'property': 'og:site_name'})
            if og_site_name:
                result['og_site_name'] = og_site_name.get('content', '').strip()
            
            # 获取H1标签
            h1_tags = soup.find_all('h1')
            if h1_tags:
                h1_texts = [h1.get_text().strip() for h1 in h1_tags if h1.get_text().strip()]
                if h1_texts:
                    result['h1_text'] = h1_texts[0]
            
            # 尝试从页面内容中提取公司名称或服务名称
            # 查找包含"版权"、"Copyright"等关键词的文本
            copyright_patterns = [
                r'©\s*[\d\-\s]*([^。|,|，|.|©|\d]+)',
                r'Copyright\s*©?\s*[\d\-\s]*([^。|,|，|.|©|\d]+)',
                r'版权所有[：:]\s*([^。|,|，|.|©]+)',
                r'版权所有\s*©?\s*([^。|,|，|.|©]+)',
            ]
            
            for pattern in copyright_patterns:
                matches = re.findall(pattern, html_content, re.IGNORECASE)
                if matches:
                    result['copyright'] = matches[0].strip()
                    break
            
            # 尝试从页面中提取系统名称
            # 查找包含"系统"、"平台"、"System"、"Platform"等关键词
            system_patterns = [
                r'([^<>]{2,20}(?:系统|平台|管理|System|Platform|Portal|Service))',
                r'<h[1-3][^>]*>([^<]+(?:系统|平台|管理|System|Platform|Portal|Service)[^<]*)</h[1-3]>',
            ]
            
            for pattern in system_patterns:
                matches = re.findall(pattern, html_content, re.IGNORECASE)
                if matches:
                    # 清理并选择最合适的匹配
                    cleaned = [m.strip() for m in matches if len(m.strip()) > 2 and len(m.strip()) < 50]
                    if cleaned:
                        result['service_name'] = cleaned[0]
                        break
            
            # 成功获取信息，跳出循环
            break
            
        except Exception as e:
            result['error'] = f"{protocol}: {str(e)}"
    
    return result

def determine_best_name(info):
    """从收集的信息中确定最佳的服务名称"""
    # 优先级顺序
    candidates = []
    
    # 最高优先级：标题
    if info['title']:
        # 清理标题，移除常见的后缀
        title = re.sub(r'[-–—].*$', '', info['title']).strip()
        title = re.sub(r'\|.*$', '', title).strip()
        # 过滤掉错误页面的标题
        if title and not re.match(r'^\d{3}', title) and 'Error' not in title and 'Not Found' not in title and 'Forbidden' not in title:
            candidates.append(('title', title))
    
    # 次高优先级：OG标题和站点名称
    if info['og_site_name']:
        candidates.append(('og_site_name', info['og_site_name']))
    if info['og_title']:
        candidates.append(('og_title', info['og_title']))
    
    # 中等优先级：应用名称和H1
    if info['application_name']:
        candidates.append(('application_name', info['application_name']))
    if info['h1_text'] and not re.match(r'^\d{3}', info['h1_text']) and 'Error' not in info['h1_text']:
        candidates.append(('h1_text', info['h1_text']))
    
    # 较低优先级：从页面提取的服务名称
    if info['service_name']:
        candidates.append(('service_name', info['service_name']))
    
    # 最低优先级：版权信息
    if info['copyright']:
        candidates.append(('copyright', info['copyright']))
    
    # 返回最佳候选
    if candidates:
        return candidates[0][1]
    
    return None

def main():
    # 去重域名
    unique_domains = list(set([d.strip() for d in domains.strip().split('\n') if d.strip()]))
    print(f"共有 {len(unique_domains)} 个唯一域名需要处理\n")
    print("使用curl_cffi模拟Chrome浏览器访问，绕过反爬检测...\n")
    
    results = []
    
    # 使用线程池并发处理
    with ThreadPoolExecutor(max_workers=10) as executor:
        future_to_domain = {executor.submit(get_service_info, domain): domain for domain in unique_domains}
        
        for future in as_completed(future_to_domain):
            domain = future_to_domain[future]
            try:
                info = future.result()
                results.append(info)
                
                # 实时打印进度
                best_name = determine_best_name(info)
                status = "✓" if info['status'] == 200 else "✗"
                print(f"[{status}] {domain}: {best_name if best_name else '未能识别服务名称'}")
                
            except Exception as e:
                print(f"[✗] {domain}: 处理出错 - {str(e)}")
                results.append({
                    'domain': domain,
                    'error': str(e)
                })
    
    # 输出最终结果
    print("\n" + "="*80)
    print("域名服务识别结果汇总（使用curl_cffi）")
    print("="*80 + "\n")
    
    # 按域名排序
    results.sort(key=lambda x: x['domain'])
    
    # 生成表格输出
    successful_results = []
    failed_results = []
    
    for result in results:
        if 'title' not in result:
            # 为缺少必要字段的结果添加默认值
            for key in ['title', 'meta_description', 'meta_keywords', 'h1_text', 
                       'og_title', 'og_site_name', 'application_name', 'server_header',
                       'x_powered_by', 'generator', 'copyright', 'company_name', 
                       'service_name', 'status', 'error']:
                if key not in result:
                    result[key] = None
        
        best_name = determine_best_name(result)
        if result.get('status') == 200:
            successful_results.append({
                'domain': result['domain'],
                'service_name': best_name if best_name else '未识别',
                'source': '网页标题' if result.get('title') else 'Meta信息'
            })
        else:
            failed_results.append({
                'domain': result['domain'],
                'error': result.get('error', '无法访问')
            })
    
    # 输出成功识别的域名
    print("成功识别的域名服务：")
    print("-" * 80)
    for item in successful_results:
        print(f"{item['domain']:<50} | {item['service_name']}")
    
    # 输出失败的域名
    if failed_results:
        print("\n无法访问的域名：")
        print("-" * 80)
        for item in failed_results:
            error_msg = item['error'] if item['error'] else '无法访问'
            print(f"{item['domain']:<50} | {error_msg[:50] if len(error_msg) > 50 else error_msg}")
    
    # 保存详细结果到JSON文件
    with open('domain_services_result_v2.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n详细结果已保存到 domain_services_result_v2.json")
    print(f"成功识别: {len(successful_results)} 个域名")
    print(f"无法访问: {len(failed_results)} 个域名")

if __name__ == "__main__":
    main()