"""Public employer feeds. No login, private API, or inferred publication dates."""
import json
import re
from datetime import datetime, timezone, timedelta
from urllib.parse import urlencode
from lxml import html

# Public, individually verified official pages; this is not Xiaomi's full inventory.
XIAOMI_DETAILS = [
    ('index', '7688662233366235435'),
    ('index', '7518973499428995181'),
    ('campus', '7670885162934716714'),
    ('internship', '7711349251435825449'),
    ('index', '7717286734920894756'),
    ('campus', '7670923797172586795'),
    ('toptalent', '7646708297261533486'),
    ('campus', '7681256024946542857'),
    ('campus', '7668582520224844038'),
    ('campus', '7697203277666765099'),
    ('toptalent', '7646711858418829574'),
]

def xiaomi_detail(raw, section, post_id):
    data = json.loads(raw)
    p = (data.get('data') or {}).get('job_post_detail')
    if data.get('code') != 0 or not isinstance(p, dict):
        raise ValueError('Xiaomi official detail schema changed')
    if str(p.get('id')) != post_id:
        raise ValueError('Xiaomi detail identity mismatch')
    if p.get('channel_online_status') != 1:
        return None
    title, duties = p.get('title'), p.get('description', '')
    if not isinstance(title, str) or not title:
        raise ValueError('Xiaomi title missing')
    if not ai_job(title, duties):
        return None
    cities = p.get('city_list') or []
    if not isinstance(cities, list):
        raise ValueError('Xiaomi city schema changed')
    recruit = (p.get('recruit_type') or {}).get('name', '')
    typ = '实习' if '实习' in recruit or section == 'internship' else '校招' if section in ['campus', 'toptalent'] or '校招' in recruit else '社招'
    published = p.get('publish_time')
    return dict(link='https://xiaomi.jobs.f.mioffice.cn/%s/position/%s/detail' % (section, post_id),
                title=title, company='小米', loc='、'.join(c.get('name', '') for c in cities if isinstance(c, dict)),
                typ=typ, hint=plain(duties)[:450], date=epoch_date(published) if published else '', kind='发布')

def xiaomi(fetch):
    rows = []
    for section, post_id in XIAOMI_DETAILS:
        row = xiaomi_detail(fetch('xiaomi-' + post_id + '.json',
            'https://xiaomi.jobs.f.mioffice.cn/api/v1/job/posts/' + post_id), section, post_id)
        if row:
            rows.append(row)
    return rows

AI = re.compile(r'混元|元宝|大模型|多模态|机器学习|深度学习|强化学习|生成式|文心|智能体|豆包|Seedance|AI\s*for\s*Science|(?<![a-z0-9])(?:AI|AIGC|LLMs?|Agents?|MaaS|TokenHub|RAG|NLP)(?![a-z0-9])', re.I)

def plain(value):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', ' ', str(value or ''))).strip()

def ai_job(title, duties):
    # Skills/qualifications alone do not establish an AI business role.
    return bool(AI.search(plain(title) + ' ' + plain(duties)))

def stamp(value):
    m = re.search(r'(20\d\d)[年/-](\d{1,2})[月/-](\d{1,2})', value or '')
    return '%s-%02d-%02d' % (m[1], int(m[2]), int(m[3])) if m else ''

def tencent_page(raw):
    data = json.loads(raw)
    payload = data.get('Data') or {}
    total, posts = payload.get('Count'), payload.get('Posts')
    if posts is None and total == 0:
        posts = []
    if data.get('Code') != 200 or not isinstance(total, int) or not isinstance(posts, list):
        raise ValueError('Tencent public feed schema changed')
    return total, posts

def tencent(fetch):
    result = {}
    for keyword in ['混元', '元宝', '大模型', 'AI', 'Agent', 'MAAS', 'TokenHub']:
        for page in range(1, 21):
            query = urlencode(dict(keyword=keyword, pageIndex=page, pageSize=100, language='zh-cn', area='cn'))
            total, posts = tencent_page(fetch('tencent-%s-%s.json' % (keyword, page), 'https://careers.tencent.com/tencentcareer/api/post/Query?' + query))
            if not posts and (page - 1) * 100 < total:
                raise ValueError('Tencent pagination incomplete')
            for p in posts:
                if p.get('IsValid') is not True or not ai_job(p['RecruitPostName'], p.get('Responsibility', '')):
                    continue
                pid = str(p['PostId'])
                result[pid] = dict(link='https://careers.tencent.com/jobdesc.html?postId=' + pid,
                    title=p['RecruitPostName'], company='腾讯', loc=p.get('LocationName', ''), typ='社招',
                    hint=' · '.join(filter(None, [p.get('BGName'), p.get('ProductName'), plain(p.get('Responsibility'))[:450]])),
                    date=stamp(p.get('LastUpdateTime')), kind='更新')
            if page * 100 >= total:
                break
        else:
            raise ValueError('Tencent pagination limit reached')
    return list(result.values())

def seed_page(raw):
    doc = html.fromstring(raw)
    jobs = []
    for a in doc.xpath('//a[contains(@href,"position/")]'):
        labels = [plain(' '.join(s.itertext())) for s in a.xpath('./div[1]/span')]
        labels = [x for x in labels if x]
        if len(labels) < 3:
            continue
        title, typ, loc = labels[:3]
        typ = {'Experienced':'社招', 'New Grad':'校招', 'Intern':'实习'}.get(typ, typ)
        jobs.append(dict(link=a.get('href').replace('http://', 'https://', 1), title=title,
                         company='字节跳动', loc=loc, typ=typ, hint='Seed · ' + title))
    if not jobs:
        raise ValueError('Seed official cards not found')
    return jobs

def bytedance(fetch):
    result = {}
    for lang in ['zh', 'en']:
        for p in seed_page(fetch('seed-' + lang + '.html', 'https://seed.bytedance.com/' + lang + '/career')):
            result[p['link']] = p
    return list(result.values())

def baidu_initial(raw):
    marker = 'window.__INITIAL_DATA__'
    if marker not in raw:
        raise ValueError('Baidu public page schema changed')
    tail = raw.split(marker, 1)[1].lstrip().removeprefix('=').lstrip()
    # Some official SSR pages contain a JS undefined value. Preserve quoted text.
    tail = re.sub(r'"(?:\\.|[^"\\])*"|\bundefined\b', lambda m: 'null' if m[0] == 'undefined' else m[0], tail)
    return json.JSONDecoder().raw_decode(tail)[0]

def baidu_job(p, kind):
    if not ai_job(p['name'], p.get('workContent', '')):
        return None
    when = p.get('updateDate') or p.get('publishDate', '')
    return dict(link='https://talent.baidu.com/jobs/detail/' + kind + '/' + p['jobId'],
                title=p['name'], company='百度', loc=p.get('workPlace', ''),
                typ={'SOCIAL':'社招', 'GRADUATE':'校招', 'INTERN':'实习'}[kind],
                hint=' · '.join(filter(None, [p.get('bgShortName'), p.get('orgName'), plain(p.get('workContent'))[:450]])),
                date=stamp(when), kind='更新' if p.get('updateDate') else '发布')

# Additional publicly indexed AI team pages. Validate the requested ID and live status.
BAIDU_DETAILS = [
    ('GRADUATE', 'a5fa362e-4ed8-4a2d-917a-5700dc8a53b9'),
    ('SOCIAL', '0af3e46b-0b08-4254-97dd-d661b0b216bc'),
    ('SOCIAL', 'eaf649de-fc55-469e-8e2a-48b0f32dd9c5'),
    ('SOCIAL', 'f3af2631-a972-4a15-a769-0d9a555780ef'),
    ('GRADUATE', 'c86db9e9-5a9d-4c36-8fa9-358ba70ce830'),
    ('INTERN', '0784332c-ea0c-43d8-bcf8-de4c10292e5d'),
    ('SOCIAL', 'dcc8622a-a4ca-4fde-a947-75e9dd2dc759'),
    ('GRADUATE', '0342bef0-e8a3-45d8-9626-f43579412583'),
]

def baidu(fetch):
    result = {}
    # The public SSR list only honors recruitType, not keyword/pageSize. Do not
    # pretend the visible first page is the employer's complete inventory.
    for kind in ['SOCIAL', 'GRADUATE', 'INTERN']:
        data = baidu_initial(fetch('baidu-' + kind + '.html', 'https://talent.baidu.com/jobs/list?recruitType=' + kind))['listData']
        if data.get('recruitType') != kind or not data.get('listDetailData'):
            raise ValueError('Baidu recruitment type mismatch')
        for p in data['listDetailData']:
            row = baidu_job(p, kind)
            if row:
                result[row['link']] = row
    for kind, jid in BAIDU_DETAILS:
        url = 'https://talent.baidu.com/jobs/detail/' + kind + '/' + jid
        detail = baidu_initial(fetch('baidu-' + jid + '.html', url))['detailData']
        if detail.get('isValid') is not True:
            continue
        if detail.get('recruitType') != kind or detail['postInfo'].get('jobId') != jid:
            raise ValueError('Baidu detail identity mismatch')
        row = baidu_job(detail['postInfo'], kind)
        if row:
            result[row['link']] = row
    return list(result.values())

def epoch_date(value):
    return datetime.fromtimestamp(float(value) / 1000, timezone(timedelta(hours=8))).date().isoformat() if value else ''

def meituan(fetch):
    result = {}
    for keyword in ['AI', '大模型', '智能体', '机器学习', '多模态']:
        for page in range(1, 41):
            raw = fetch('meituan-%s-%s.json' % (keyword, page),
                        'https://zhaopin.meituan.com/api/official/job/getJobList',
                        payload={'page': {'pageNo': page, 'pageSize': 100}, 'jobShareType': '1', 'keywords': keyword})
            response = json.loads(raw)
            data = response.get('data') or {}
            posts, pagination = data.get('list'), data.get('page') or {}
            total = pagination.get('totalCount')
            if response.get('status') != 1 or not isinstance(posts, list) or not isinstance(total, int):
                raise ValueError('Meituan public feed schema changed')
            if pagination.get('pageNo') != page or (not posts and (page - 1) * 100 < total):
                raise ValueError('Meituan pagination incomplete')
            for p in posts:
                if p.get('jobStatus') != '000' or not ai_job(p['name'], p.get('jobDuty', '')):
                    continue
                jid = str(p['jobUnionId'])
                typ = {'1': '校招', '2': '实习', '3': '社招'}.get(str(p.get('jobType')), '')
                section = 'social' if typ == '社招' else 'campus'
                when = p.get('refreshTime') or p.get('firstPostTime')
                result[jid] = dict(link='https://zhaopin.meituan.com/web/position/detail?' + urlencode({'highlightType': section, 'jobUnionId': jid}),
                    title=p['name'], company='美团', typ=typ,
                    loc=' / '.join(x['name'] for x in (p.get('cityList') or []) if x.get('name')),
                    hint=' · '.join([x['name'] for x in (p.get('department') or []) if x.get('name')] + [plain(p.get('jobDuty'))[:450]]),
                    date=epoch_date(when), kind='更新' if p.get('refreshTime') else '发布')
            if page * 100 >= total:
                break
        else:
            raise ValueError('Meituan pagination limit reached')
    return list(result.values())

# Publicly indexed official detail pages. This curated list is not JD's full feed.
JD_DETAILS = ['228398', '228352', '228490', '227045', '227351', '227043',
              '225947', '228329', '223660', '223112', '228619', '219990']

def jd_detail(raw, jid):
    doc = html.fromstring(raw)
    # Closed public details redirect to the official homepage. Do not keep them.
    if doc.xpath('//title/text()') == ['京东招聘-首页'] and not doc.xpath('//input[@id="requirementId"]'):
        return None
    if doc.xpath('//input[@id="requirementId"]/@value') != [jid]:
        raise ValueError('JD detail identity mismatch')
    title = plain(' '.join(doc.xpath('//h1[contains(@class,"post-name")]//text()')))
    duties = plain(' '.join(doc.xpath('//h2[contains(.,"岗位描述")]/following-sibling::div[1]//text()')))
    if not title or not duties:
        raise ValueError('JD detail schema changed')
    if not doc.xpath('//*[contains(@onclick,"applyBtn(")]'):
        raise ValueError('JD application entry missing')
    if not ai_job(title, duties):
        return None
    fields = {}
    for element in doc.xpath('//div[contains(@class,"post-info")]/span'):
        text = plain(' '.join(element.itertext()))
        if '：' in text:
            key, value = text.split('：', 1)
            fields[key] = value.strip()
    return dict(link='https://zhaopin.jd.com/web/job-info-detail?requementId=' + jid,
                title=title, company='京东', loc=fields.get('工作地点', ''), typ='社招',
                hint=' · '.join(filter(None, [fields.get('所属部门'), duties[:450]])),
                date=stamp(fields.get('发布时间')), kind='发布')

def jd(fetch):
    rows = []
    for jid in JD_DETAILS:
        url = 'https://zhaopin.jd.com/web/job-info-detail?requementId=' + jid
        row = jd_detail(fetch('jd-' + jid + '.html', url), jid)
        if row:
            rows.append(row)
    return rows
