"""Contract checks for public employer parsers; no network access required."""
import json
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import official


def ssr(value):
    return '<script>window.__INITIAL_DATA__=' + json.dumps(value) + ';</script>'


class OfficialTests(unittest.TestCase):
    def test_tencent_empty_and_changed_schema(self):
        self.assertEqual(official.tencent_page('{"Code":200,"Data":{"Count":0,"Posts":null}}'), (0, []))
        for count in [1, None]:
            with self.assertRaises(ValueError):
                official.tencent_page(json.dumps({'Code': 200, 'Data': {'Count': count, 'Posts': None}}))

    def test_tencent_pagination_duplicates_and_closed_roles(self):
        calls = []
        def fetch(key, url):
            q = parse_qs(urlsplit(url).query)
            calls.append((q['keyword'][0], q['pageIndex'][0]))
            valid = dict(PostId='42', RecruitPostName='混元产品经理', Responsibility='大模型产品', IsValid=True,
                         LocationName='深圳', LastUpdateTime='2026年12月18日')
            posts = [valid, dict(valid, PostId='closed', IsValid=False),
                     dict(valid, PostId='unrelated', RecruitPostName='财务经理', Responsibility='会计')]
            return json.dumps({'Code': 200, 'Data': {'Count': 101, 'Posts': posts}})
        jobs = official.tencent(fetch)
        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0]['date'], '2026-12-18')
        self.assertEqual(jobs[0]['link'], 'https://careers.tencent.com/jobdesc.html?postId=42')
        self.assertIn(('AI', '2'), calls)

    def test_seed_intern_city_and_missing_date(self):
        page = '<a href="http://jobs.bytedance.com/position/123/detail"><div><span>AI Research</span><span>Intern</span><span>San Jose</span></div></a>'
        row = official.seed_page(page)[0]
        self.assertEqual((row['typ'], row['loc']), ('实习', 'San Jose'))
        self.assertTrue(row['link'].startswith('https://'))
        self.assertNotIn('date', row)

    def test_baidu_undefined_preserves_quoted_text(self):
        parsed = official.baidu_initial('window.__INITIAL_DATA__={"missing":undefined,"text":"undefined"};')
        self.assertEqual(parsed, {'missing': None, 'text': 'undefined'})

    def test_baidu_uses_job_id_and_duties(self):
        row = official.baidu_job(dict(name='销售实习生', workContent='负责AI云业务推广',
                                      jobId='public-job-id', postId='internal-post-id', workPlace='北京市',
                                      publishDate='2026-12-18'), 'INTERN')
        self.assertTrue(row['link'].endswith('/INTERN/public-job-id'))
        self.assertEqual(row['typ'], '实习')
        self.assertEqual(row['kind'], '发布')
        self.assertIsNone(official.baidu_job(dict(name='财务经理', workContent='会计', requirements='熟悉AI', jobId='x'), 'SOCIAL'))

    def test_baidu_rejects_wrong_detail_identity(self):
        def fetch(key, url):
            if '/list?' in url:
                kind = parse_qs(urlsplit(url).query)['recruitType'][0]
                return ssr({'listData': {'recruitType': kind, 'listDetailData': [dict(name='AI工程师', jobId='list-job')]}})
            return ssr({'detailData': {'isValid': True, 'recruitType': 'SOCIAL', 'postInfo': {'jobId': 'wrong'}}})
        with patch.object(official, 'BAIDU_DETAILS', [('SOCIAL', 'requested')]):
            with self.assertRaisesRegex(ValueError, 'identity'):
                official.baidu(fetch)

    def test_meituan_pagination_status_types_and_dates(self):
        calls = []
        def fetch(key, url, payload):
            page = payload['page']['pageNo']
            calls.append((payload['keywords'], page))
            row = dict(jobUnionId='42', name='AI产品实习生', jobDuty='负责智能体产品',
                       jobStatus='000', jobType='2', cityList=[{'name': '北京市'}, {'name': '上海市'}],
                       department=[{'name': 'AI平台'}], refreshTime=1797609600000)
            posts = [row, dict(row, jobUnionId='closed', jobStatus='001'),
                     dict(row, jobUnionId='unrelated', name='财务经理', jobDuty='会计', jobRequirement='熟悉AI')]
            return json.dumps(dict(status=1, data=dict(list=posts, page=dict(pageNo=page, totalCount=101))))
        jobs = official.meituan(fetch)
        self.assertEqual(len(jobs), 1)
        self.assertEqual((jobs[0]['typ'], jobs[0]['loc'], jobs[0]['date']), ('实习', '北京市 / 上海市', '2026-12-19'))
        self.assertIn(('AI', 2), calls)
        self.assertIn('jobUnionId=42', jobs[0]['link'])

    def test_jd_identity_and_ai_duties(self):
        page = '''<input id="requirementId" value="42"><h1 class="post-name">产品运营</h1>
          <div class="post-info"><span>工作地点：北京市</span><span>所属部门：JoyAI</span><span>发布时间：2026-12-01</span></div>
          <h2>岗位描述</h2><div>负责AI产品用户增长</div><h2>任职要求</h2><div>运营经验</div>
          <a onclick="applyBtn()">立即申请</a>'''
        row = official.jd_detail(page, '42')
        self.assertEqual((row['loc'], row['date'], row['typ']), ('北京市', '2026-12-01', '社招'))
        self.assertTrue(row['link'].endswith('requementId=42'))
        with self.assertRaisesRegex(ValueError, 'identity'):
            official.jd_detail(page, '43')
        self.assertIsNone(official.jd_detail(page.replace('负责AI产品用户增长', '负责用户增长').replace('运营经验', '了解AI'), '42'))

    def test_nullable_meituan_fields_and_closed_jd(self):
        def fetch(key, url, payload):
            return json.dumps(dict(status=1, data=dict(list=[dict(jobUnionId='42', name='AI工程师',
                jobDuty=None, jobStatus='000', jobType='3', cityList=None, department=None)],
                page=dict(pageNo=payload['page']['pageNo'], totalCount=1))))
        row = official.meituan(fetch)[0]
        self.assertEqual(row['loc'], '')
        self.assertIsNone(official.jd_detail('<title>京东招聘-首页</title><main>首页</main>', '42'))


    def test_xiaomi_identity_status_types_and_duties(self):
        post = dict(id='42', title='商务实习生', description='协助大模型解决方案售前与客户拓展',
                    requirement='本科', city_list=[dict(name='北京'), dict(name='上海')],
                    recruit_type=dict(name='实习'), publish_time=1795439230929, channel_online_status=1)
        def raw():
            return json.dumps(dict(code=0, data=dict(job_post_detail=post)))
        row = official.xiaomi_detail(raw(), 'internship', '42')
        self.assertEqual(row['typ'], '实习')
        self.assertEqual(row['loc'], '北京、上海')
        self.assertEqual(row['date'], '2026-11-23')
        self.assertEqual(row['link'], 'https://xiaomi.jobs.f.mioffice.cn/internship/position/42/detail')
        with self.assertRaisesRegex(ValueError, 'identity'):
            official.xiaomi_detail(raw(), 'internship', '43')
        post['channel_online_status'] = 0
        self.assertIsNone(official.xiaomi_detail(raw(), 'internship', '42'))
        post.update(channel_online_status=1, description='负责客户拓展', requirement='熟悉大模型')
        self.assertIsNone(official.xiaomi_detail(raw(), 'internship', '42'))
        post.update(title='大模型平台产品经理', city_list=None, recruit_type=None, publish_time=None)
        self.assertEqual(official.xiaomi_detail(raw(), 'campus', '42')['typ'], '校招')
        with self.assertRaisesRegex(ValueError, 'schema'):
            official.xiaomi_detail('{"code":0,"data":{}}', 'campus', '42')


if __name__ == '__main__':
    unittest.main()
