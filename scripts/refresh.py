"""Build a local, static job index. Python 3.9+, lxml, curl."""
import argparse, json, os, re, subprocess, time, hashlib
from pathlib import Path
from datetime import datetime, timezone, timedelta
from urllib.parse import urljoin, urlsplit
from lxml import html
import official

dest = Path(__file__).resolve().parents[1]/'dist'/'data.js'
parser = argparse.ArgumentParser()
parser.add_argument('--cache', type=Path, help='Read public HTML from an optional development snapshot')
parser.add_argument('--skip-offer', action='store_true')
parser.add_argument('--only-official', action='store_true', help='Update employer feeds while retaining other sources')
args = parser.parse_args()
tz = timezone(timedelta(hours=8))
today = datetime.now(tz).date().isoformat()
urls = ["https://jobs.ivyea.com","https://offerdao.ai","https://datahub.ac.cn/ai-jobs","https://bonjour.bio/jobs-mapping","https://jobs.dinq.me","https://findaijobs.cn","https://www.jdwatch.work","https://aihumanjobs.com","https://aijobs.ai","https://aivacancy.io"]
names = ['Ivyea','Offer岛','DataHub','Bonjour','DINQ','能工智人','JDWatch','AI Human Jobs','AIJobs','AIVacancy']
boards = [('Waymo','waymo','https://careers.withwaymo.com'),
          ('Verkada','verkada','https://job-boards.greenhouse.io'),
          ('Figure AI','figureai','https://job-boards.greenhouse.io'),
          ('Scale AI','scaleai','https://job-boards.greenhouse.io'),
          ('Mistral AI','mistral','https://jobs.ashbyhq.com')]
names.extend(b[0] for b in boards)
urls.extend(b[2] for b in boards)
names.extend(['腾讯官方招聘','字节 Seed 官方招聘','百度官方招聘','美团官方招聘','京东官方招聘','小米官方招聘'])
urls.extend(['https://careers.tencent.com','https://seed.bytedance.com','https://talent.baidu.com','https://zhaopin.meituan.com','https://zhaopin.jd.com','https://xiaomi.jobs.f.mioffice.cn'])
sources = [dict(name=n,url=u) for n,u in zip(names,urls)]
for source,scope in zip(sources[15:],[
    '官方公开检索接口：混元、元宝、大模型、AI、Agent、MAAS、TokenHub 关键词逐页检索，按职责过滤 AI 相关岗位',
    'Seed 中英文招聘页公开展示的热门职位，非字节全量招聘库',
    '社招、校招、实习列表各首屏，以及已核验的 8 个官方详情页，非百度全量招聘库',
    '官方公开接口：AI、大模型、智能体、机器学习、多模态五组关键词逐页检索，筛选开放且职责相关岗位',
    '公开可访问的 12 个官方详情页，核对岗位 ID、职责和申请入口，非京东全量招聘库',
    '公开可访问的 11 个官方详情页，核对岗位 ID、开放状态与 AI 职责，非小米全量招聘库',
]):source['scope']=scope
old = json.loads(dest.read_text().split('=',1)[1].rstrip(';\n')) if dest.exists() else {}
state=Path(__file__).with_name('state.json')
if old and 'sources' not in old:
    meta=json.loads(state.read_text())
    old['sources']=meta['sources']
    for r in old['jobs']:r['s']=meta['ids'][r['id']]
rows = []
issues = []
def fetch(key,url,token=None,payload=None):
    if not token and args.cache and (args.cache/key).is_file():
        return (args.cache/key).read_text()
    time.sleep(.65)
    cmd=['curl','--max-time','25','--compressed','-fsS']
    if token:
        cmd += ['-H','@-']
    else:
        cmd += ['-L','--proto-redir','=https']
    if payload is not None:
        cmd += ['-H','Content-Type: application/json','--data-binary',json.dumps(payload,ensure_ascii=False)]
    p=subprocess.run(cmd+[url],input=('Authorization: Bearer '+token+'\n').encode() if token else None,capture_output=True)
    if p.returncode: raise ValueError('HTTP fetch failed')
    return p.stdout.decode()
def page(key,path=''):
    return html.fromstring(fetch(str(key),urls[sid]+path))
def clean(x):
    if isinstance(x,list): x=' / '.join(str(y) for y in x if y)
    return re.sub(r'\s+',' ',str(x or '')).strip()
def many(e,q):
    return [clean(' '.join(a.itertext()) if hasattr(a,'itertext') else a) for a in e.xpath(q)]
def one(e,q):
    return next(iter(many(e,q)),'')
def classify(title,hint):
    rules=[
        ('设计创意',r'设计师|交互设计|视觉设计|美术|动效|designer|creative director|剪辑'),
        ('销售商务',r'商务|销售|商业拓展|商业化拓展|客户成功|客户经理|大客户|售前|合作伙伴|渠道经理|解决方案经理|\b(?:bd|bdr|gtm|sales|partnerships?|revenue)\b|account executive|customer success|business development|go.to.market'),
        ('市场营销',r'市场|营销|品牌|公关|传播|广告投放|媒介|达人|海外推广|用户增长|marketing|brand |growth|communications|public affairs'),
        ('运营内容',r'运营|社区|社群|内容|文案|编辑|博主|创作者|编导|\b(?:operations?|ops|content|creator|writer|editor|community|copywriter|linguist)\b'),
        ('产品经理',r'产品经理|产品专家|产品实习|产品负责人|产品策划|产品助理|产品总监|产品岗|产品管理|产品规划|项目经理|product (?:manager|lead|owner|management)|program manager|\bpm\b'),
        ('算法研究',r'研究员|研究实习|科学家|算法|深度学习|强化学习|机器学习|research|machine learning|scientist|大模型训练|预训练|后训练|模型训练|多模态|\bnlp\b|\bml\b'),
        ('工程技术',r'工程|开发|前端|后端|软件|硬件|架构|运维|开发者|测试|编程|安全|infra|engineer|developer|architect|sre|programmer|技术|研发|机器人|全栈|平台|客户端'),
        ('人事职能',r'人事|人力|财务|法务|行政|招聘|税务|会计|人才|hrbp|法务|legal|finance|counsel|recruit|talent|human resources|people partner'),
        ('数据标注',r'数据|标注|训练师|评测|ai train|tutor|data|annotat|evaluator|rater'),
    ]
    for v in (title,hint):
        for label,pat in rules:
            if re.search(pat,v,re.I): return label
    return '其他岗位'
def add(link,title,company,loc='',typ='',hint='',date='',kind='标注',salary='',remote=False,project=False):
    url=urljoin(urls[sid],link)
    host=urlsplit(url).hostname or ''
    allowed={urlsplit(urls[sid]).hostname.removeprefix('www.')}
    if sid==16:allowed.update(['jobs.bytedance.com','job.toutiao.com'])
    if not link or not host or host.removeprefix('www.') not in allowed or urlsplit(url).scheme!='https': return
    title,company,loc,typ,hint,salary=map(clean,(title,company,loc,typ,hint,salary))
    if not title or not company or re.search('(?:https?://)|[\\w.-]+@[\\w.-]+',title+company+loc,re.I):return
    if company in ['智谱华章','智谱AI','智谱','智谱 AI']:company='智谱 AI'
    if 'MiniMax'==company or company.lower()=='minimax':company='MiniMax'
    if salary in ['—','薪资面议','面议','-','N/A']:salary=''
    remote=bool(remote or re.search(r'远程|居家办公|\bremote\b',loc+' '+typ+' '+title,re.I))
    overseas=bool(7<=sid<15 or re.search('新加坡|美国|日本|韩国|英国|法国|东京|伦敦|硅谷|旧金山|北美|巴黎|海外|科威特|Kuwait|Singapore|San Francisco|San Jose|Seattle|Tokyo|London|New York',loc,re.I))
    if re.search('北京|上海|杭州|深圳|广州|成都|南京|武汉|苏州|大连|合肥|长沙|中国|Beijing|Shanghai|Shenzhen',loc,re.I): overseas=False
    if not loc or loc.lower() in ['remote','worldwide','country rules vary','不限','-','全国','远程']:
        loc='地域要求见原文' if remote else loc or '地点见原文'
    kinds=[]
    for name,pat in [('实习',r'实习|\bintern(?:ship)?\b'),('校招',r'校招|校园招聘|应届|new grad'),('社招',r'社招'),('全职',r'正式|full.time|全职'),('兼职',r'兼职|part.time')]:
        if re.search(pat,typ+' '+title,re.I):kinds.append(name)
    date=(re.search(r'20\d\d-\d\d-\d\d',date.replace('/','-')) or [''])[0]
    if date>today: date=''
    if sid==6 and not date:return
    if loc=='地域要求见原文':
        for area in ['US','USA','UK','EU','India','Canada','Australia','Germany','Europe','Brazil','United States']:
            if re.search(r'\b'+area+r'\b',title,re.I):
                loc=area
                break
    obj=dict(id=hashlib.sha1(url.encode()).hexdigest()[:14],s=sid,url=url,title=title,company=company,loc=loc,category='其他岗位' if project else classify(title,hint),types=kinds,overseas=overseas)
    for k,v in dict(date=date,kind=kind if date else '',salary=salary,remote=remote,hint=hint,typ=typ,project=project).items():
        if v:obj[k]=v
    rows.append(obj)
def ivyea():
    companies={a.get('href').split('/')[-1]:one(a,'.//b') for a in page('i','/companies').xpath('//a[contains(@href,"/companies/")]')}
    for slug in 'stepfun minimax zhipu modelbest moonshot baichuan deepseek tusiart unitree shengshu aisphere 01ai zhipuai modaleap frontis 51world'.split():
        if not companies.get(slug):continue
        try:d=page('iv-'+slug,'/companies/'+slug)
        except Exception:
            issues.append((sid,slug))
            rows.extend(x for x in old.get('jobs',[]) if x['s']==sid and x['company']==companies[slug])
            continue
        for a in d.xpath('//div[@class="row"]'):
            m=many(a,'./div/div/span')+['','']
            when=one(a,'.//span[@class="when"]/@title')
            add(one(a,'./div/a/@href'),one(a,'./div/a'),companies[slug],m[0],m[1],' · '.join(many(a,'./div/div/a')),when,'发布' if re.search('官方发布 20',when) else '收录')
def offer():
    if args.skip_offer: return
    cfg=Path(os.getenv("OFFERDAO_CONFIG",str(Path.home()/'.offerdao/config.json')))
    key=os.getenv('OFFERDAO_API_KEY') or json.loads(cfg.read_text()).get('apiKey')
    if not key:return
    for offset in range(0,240,30):
        data=json.loads(fetch('',urls[1]+'/api/postings/search?limit=30&offset='+str(offset),key))['items']
        for r in data:
            add('/j/'+str(r['posting_id']),r['role'],r['organization'],r.get('location'),r.get('employment_type'),r.get('role_tags'),r.get('published_at') or '','发布')
        if len(data)<30:break
def datahub():
    for code,co,title,loc,typ,sal in [
        ('92e23dd5a044','阶跃星辰','产品实习生（MaaS平台方向）','北京','实习','300–350 元/天'),
        ('0fa1f985968c','智谱AI','阿尔法社区经理','杭州','','25–50K'),
        ('9284732af34e','MiniMax','法务 - 诉讼方向(A07791)','上海','','40–60K')]:
        add('/ai-jobs/jobs/job_'+code+'.html',title,co,loc,typ,'','2026-12-09','收录',sal)
def bonjour():
    for a in page('b','/jobs').xpath('//div[@data-testid="job-list-row"]'):
        m=many(a,'.//div[@data-testid="job-list-row-facts"]/span')+['','','']
        add(one(a,'./a/@href'),one(a,'.//span[@data-testid="job-list-row-role"]'),one(a,'.//span[@data-testid="job-list-row-team"]'),m[0],m[1],salary=m[2])
def campus():
    for a in page('f','/jobs').xpath('//article[.//a[starts-with(@href,"/jobs/")]]'):
        m=many(a,'./span')+['','','']
        add(one(a,'./a/@href'),one(a,'./h2'),one(a,'./div/span'),m[1],m[0],m[2],one(a,'./strong/@title').split('核验于')[-1],'核验',project=True)
def jd():
    for a in page(6,'/').xpath('//a[starts-with(@href,"/jobs/")][.//h3]'):
        m=many(a,'.//span')+['','','','']
        add(a.get('href'),one(a,'.//h3'),m[0],m[3],hint=m[2],date=one(a,'.//time/@datetime'))
def human():
    for key,path in [('7','/'),('anth','/company/anthropic/')]:
        for a in page(key,path).xpath('//a[starts-with(@href,"/jobs/")][.//h2]'):
            m=one(a,'./div/div').split(' · ')
            if key=='anth':m.insert(0,'Anthropic')
            add(a.get('href'),one(a,'.//h2'),m[0],m[1] if len(m)>1 else '',hint=one(a,'./span'),date=m[-1],remote='Remote' in m)
def aijobs():
    for key,path in [('a','/jobs'),('8','/')]:
        for a in page(key,path).xpath('//a[contains(@href,"/job/")]'):
            d=a[0]
            m=many(d,'./div[1]//span')
            add(a.get('href'),one(d,'./div[1]/div[1]/div[1]'),one(d,'./div[2]/div/div/span'),one(d,'./div[2]/div/span/span'),' · '.join(x for x in m if not x.startswith('Salary:')),salary=next((x[7:].strip() for x in m if x.startswith('Salary:')),''))
def vacancy():
    for key,path in [('9','/'),('v','/jobs')]:
        for a in page(key,path).xpath('//a[@data-ts]'):
            m=many(a,'./span[3]/span')+['','']
            date=datetime.fromtimestamp(int(a.get('data-ts'))/1000,tz).date().isoformat()
            loc=a.get('data-region','')
            add(a.get('href'),one(a,'./span[2]'),one(a,'.//b'),loc,m[0],date=date,salary=m[1],remote=a.get('data-remote')=='1')
def intern():
    company,slug,host=boards[sid-10]
    ashby=slug=='mistral'
    url='https://api.ashbyhq.com/posting-api/job-board/mistral.ai' if ashby else f'https://boards-api.greenhouse.io/v1/boards/{slug}/jobs'
    for x in json.loads(fetch(slug+'.board.json',url))['jobs']:
        if not re.search(r'\bintern(?:ship)?\b',x['title'],re.I) or x.get('isListed') is False:continue
        loc=x['location'] if ashby else x['location']['name']
        stamp=x.get('publishedAt' if ashby else 'first_published')
        when=datetime.fromisoformat(stamp.replace('Z','+00:00')).astimezone(tz).date().isoformat() if stamp else ''
        add(x['jobUrl' if ashby else 'absolute_url'],x['title'],company,loc,typ='实习',date=when,kind='发布',remote=x.get('isRemote',False))

def employer():
    adapter=[official.tencent,official.bytedance,official.baidu,official.meituan,official.jd,official.xiaomi][sid-15]
    for row in adapter(fetch):add(**row)

successful=0
for sid,fn in enumerate([ivyea,offer,datahub,bonjour,None,campus,jd,human,aijobs,vacancy]+[intern]*len(boards)+[employer]*6):
    if args.only_official and sid<15:
        rows.extend(j for j in old.get('jobs',[]) if j['s']==sid)
        if sid<len(old.get('sources',[])):sources[sid]=old['sources'][sid]
        continue
    if not fn:continue
    start=len(rows)
    try:fn()
    except Exception as e:
        issues.append((sid,type(e).__name__))
        del rows[start:]
    if len(rows)==start:
        issues.append((sid,'no new data'))
        rows.extend(j for j in old.get('jobs',[]) if j['s']==sid)
        sources[sid]['checked']=old['sources'][sid].get('checked','') if sid<len(old.get('sources',[])) else ''
        sources[sid]['cached']=True
    else:
        if sid!=2: successful+=1
        sources[sid]['checked']='2026-12-20' if sid==2 else today
    if any(i[0]==sid for i in issues):sources[sid]['partial']=True
    print(names[sid],len(rows)-start,flush=True)
def norm(s):return re.sub(r'[\s/、,，·()（）-]+','',s.lower())
seen=set()
jobs=[]
for r in sorted(rows,key=lambda j:(j['s']>=15,bool(j.get('salary')),j.get('date','')),reverse=True):
    if r.get('date') and r['date']<(datetime.now(tz).date()-timedelta(days=180)).isoformat():continue
    identity=(norm(r['company']),norm(r['title']),norm(r['loc']))
    if r['url'] in seen or identity in seen:continue
    seen.update([identity,r['url']])
    jobs.append(r)
if not successful or len(jobs)<max(50,len(old.get('jobs',[]))*.7):raise SystemExit('Insufficient records, existing index retained')
picks={
    '21291':'把 Kimi 接入销售、运营和财务等业务流程，开发 Agent 工具，打通 MCP 与内部系统。',
    '21717':'跟踪 AI 编程和 Agent 的技术进展，试用开源项目并分析效果，给团队提供研究参考。',
    '21842':'围绕个人 AI 助手的插件生态做用户增长，设计运营活动，评估插件使用情况。',
    '21406':'参与具身智能系统研发，建设大规模训练能力，在真实机器人上验证效果。',
    '17179':'向企业客户介绍 GLM 系列大模型，了解客户的实际业务需求并推进合作。',
    '19051':'面向企业客户拓展大模型 API 业务，协调团队资源，跟进销售机会和客户需求。',
    '21591':'围绕模型服务平台（MaaS）拓展战略客户，制定合作方案，推动项目落地。'
}
for r in jobs:
    num=r['url'].split('/')[-1]
    if r['s']==0 and num in picks and not args.only_official:
        r['summary']=picks[num]
        try:
            target=one(html.fromstring(fetch('ivjob-'+num,r['url'])),'//a[contains(@class,"primary")]/@href')
            if target.startswith(('https://app.mokahr.com/','https://vrfi1sk8a0.jobs.feishu.cn/')):r['apply']=target
        except Exception:pass
for r in jobs:
    if r.get('project'):r['category']='其他岗位'
    if r.get('kind')=='来源日期':r['kind']='标注'
    if r.get('kind')=='来源核验':r['kind']='核验'
meta=dict(sources=sources,ids={r['id']:r.pop('s') for r in jobs})
result=dict(date=today,jobs=jobs)
state_tmp=state.with_suffix('.tmp')
state_tmp.write_text(json.dumps(meta,ensure_ascii=False,sort_keys=True,indent=1)+'\n')
tmp=dest.with_suffix('.tmp')
tmp.write_text('window.JOB_DATA='+json.dumps(result,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+';\n')
state_tmp.replace(state)
tmp.replace(dest)
print('Total',len(jobs),'issues',issues)
