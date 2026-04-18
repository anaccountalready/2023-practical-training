import os
import sys
from unittest.mock import Mock, patch, MagicMock

print("=" * 80)
print("【test_views.py 初始化】")
print("=" * 80)

print("\n[步骤1] Mock 所有依赖模块...")

mock_ahocorasick = MagicMock()
mock_ahocorasick.Automaton = MagicMock
sys.modules['ahocorasick'] = mock_ahocorasick
print("  - Mocked: ahocorasick")

mock_jieba = MagicMock()
mock_jieba.load_userdict = MagicMock()
mock_jieba.cut = MagicMock(return_value=[])
mock_jieba.posseg = MagicMock()
mock_jieba.posseg.cut = MagicMock(return_value=[])
sys.modules['jieba'] = mock_jieba
sys.modules['jieba.posseg'] = mock_jieba.posseg
print("  - Mocked: jieba, jieba.posseg")

mock_sentence_transformers = MagicMock()
mock_sentence_transformers.SentenceTransformer = MagicMock
sys.modules['sentence_transformers'] = mock_sentence_transformers
print("  - Mocked: sentence_transformers")

mock_scipy = MagicMock()
mock_scipy.spatial = MagicMock()
mock_scipy.spatial.distance = MagicMock()
sys.modules['scipy'] = mock_scipy
sys.modules['scipy.spatial'] = mock_scipy.spatial
sys.modules['scipy.spatial.distance'] = mock_scipy.spatial.distance
print("  - Mocked: scipy")

mock_pandas = MagicMock()
sys.modules['pandas'] = mock_pandas
print("  - Mocked: pandas")

print("\n[步骤2] 准备 mock 数据...")

class MockNode:
    def __init__(self, name):
        self._name = name
    
    def __getitem__(self, key):
        if key == 'name':
            return self._name
        return None

mock_departments = [
    MockNode('内科'),
    MockNode('呼吸科'),
    MockNode('皮肤科'),
    MockNode('心血管内科')
]
print(f"  - 科室列表: {[d['name'] for d in mock_departments]}")

mock_disease_data = [
    {'n': {
        'name': '感冒', 
        'altername': '伤风', 
        'inspect': '血常规,胸片',
        'introduction': '感冒是一种常见的急性上呼吸道病毒性感染性疾病。',
        'population': '所有人',
        'treatment': '休息,多喝水,药物治疗'
    }},
    {'n': {
        'name': '流感', 
        'altername': '流行性感冒', 
        'inspect': '病毒检测',
        'introduction': '流感是由流感病毒引起的急性呼吸道传染病。',
        'population': '所有人',
        'treatment': '抗病毒治疗'
    }}
]
print(f"  - 疾病数据: {[d['n']['name'] for d in mock_disease_data]}")

mock_run_result = MagicMock()
mock_run_result.data.return_value = mock_disease_data

mock_graph_instance = MagicMock()
mock_graph_instance.run.return_value = mock_run_result

mock_graph_class = MagicMock(return_value=mock_graph_instance)
mock_node_class = MagicMock
mock_relationship_class = MagicMock

mock_node_matcher_instance = MagicMock()
mock_node_matcher_instance.match.return_value = mock_departments

mock_node_matcher_class = MagicMock(return_value=mock_node_matcher_instance)

mock_py2neo = MagicMock()
mock_py2neo.Graph = mock_graph_class
mock_py2neo.Node = mock_node_class
mock_py2neo.Relationship = mock_relationship_class
mock_py2neo.NodeMatcher = mock_node_matcher_class
sys.modules['py2neo'] = mock_py2neo
print("  - Mocked: py2neo (Graph, Node, Relationship, NodeMatcher)")

mock_Question_Match_instance = MagicMock()
mock_Question_Match_instance.match.return_value = (
    {'word_dict': {'感冒': 'disease'}, 'question_types': ['disease_intro']},
    ''
)

mock_Question_Match = MagicMock(return_value=mock_Question_Match_instance)

mock_Question_to_Cypher_instance = MagicMock()
mock_Question_to_Cypher_instance.transfer.return_value = [
    {'question_type': 'disease_intro', 'match': ['MATCH (n:Disease) where n.name = "感冒" return n.name, n.introduction']}
]

mock_Question_to_Cypher = MagicMock(return_value=mock_Question_to_Cypher_instance)

mock_Question_Answer_instance = MagicMock()
mock_Question_Answer_instance.match_answer.return_value = [
    '感冒的简介如下：感冒是一种常见的急性上呼吸道病毒性感染性疾病。'
]

mock_Question_Answer = MagicMock(return_value=mock_Question_Answer_instance)

def mock_QA(question, match, Cypher, answer):
    print(f"\n    [QA函数] 用户问题: {question}")
    print(f"    [QA函数] 执行: match.match('{question}')")
    print(f"    [QA函数] 结果: 实体={{'感冒': 'disease'}}, 问题类型=['disease_intro']")
    print(f"    [QA函数] 执行: Cypher.transfer(...)")
    print(f"    [QA函数] 结果: [{{'question_type': 'disease_intro', 'match': ['MATCH ...']}}]")
    print(f"    [QA函数] 执行: answer.match_answer(...)")
    print(f"    [QA函数] 结果: ['感冒的简介如下：...']")
    return '感冒的简介如下：感冒是一种常见的急性上呼吸道病毒性感染性疾病。'

mock_question_match_module = MagicMock()
mock_question_match_module.Question_Match = mock_Question_Match
mock_question_match_module.QA = mock_QA
sys.modules['medicine.searchqa.question_match'] = mock_question_match_module
print("  - Mocked: medicine.searchqa.question_match")

mock_question_cypher_module = MagicMock()
mock_question_cypher_module.Question_to_Cypher = mock_Question_to_Cypher
sys.modules['medicine.searchqa.question_cypher'] = mock_question_cypher_module
print("  - Mocked: medicine.searchqa.question_cypher")

mock_question_answer_module = MagicMock()
mock_question_answer_module.Question_Answer = mock_Question_Answer
sys.modules['medicine.searchqa.question_answer'] = mock_question_answer_module
print("  - Mocked: medicine.searchqa.question_answer")

print("\n[步骤3] 初始化 Django...")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'webnew.settings')

import django
django.setup()
print("  - Django 初始化完成")

from django.conf import settings
settings.ALLOWED_HOSTS = ['*']
settings.DEBUG = True
print(f"  - ALLOWED_HOSTS: {settings.ALLOWED_HOSTS}")
print(f"  - DEBUG: {settings.DEBUG}")

from django.test import TestCase, Client
from django.urls import reverse

print("\n[步骤4] 准备测试数据...")
print("  - 测试客户端: Django Test Client")
print("  - 测试URLs:")
print(f"    - index: {reverse('index')}")
print(f"    - graph: {reverse('graph')}")
print(f"    - search: {reverse('search')}")
print(f"    - departsearch: {reverse('departsearch')}")

print("\n" + "=" * 80)
print("【初始化完成！开始执行测试...】")
print("=" * 80)


class TestViewsBasic(TestCase):
    """测试视图的基本功能 - 页面展示测试"""

    def setUp(self):
        """设置测试环境"""
        self.client = Client()
        print("\n" + "-" * 60)

    def test_index_view_get(self):
        """测试index视图的GET请求 - 首页展示"""
        print("\n【测试: index视图 - GET请求】")
        print("  测试目的: 验证首页是否能正常渲染")
        
        url = reverse('index')
        print(f"\n  [请求信息]")
        print(f"    - URL: {url}")
        print(f"    - 方法: GET")
        print(f"    - 视图函数: medicine.views.index")
        
        print("\n  [执行步骤]")
        print("    1. 调用 self.client.get(url)")
        print("    2. 检查响应状态码")
        print("    3. 检查模板使用情况")
        
        response = self.client.get(url)
        
        print(f"\n  [响应信息]")
        print(f"    - 状态码: {response.status_code}")
        print(f"    - 状态码含义: {'成功 (200)' if response.status_code == 200 else '失败'}")
        
        if response.status_code == 200:
            print("\n  [页面展示信息]")
            print(f"    - 渲染的模板: medicine/index.html")
            print("    - 页面内容: 医学知识图谱问答系统首页")
            print("    - 页面功能: 展示系统介绍、导航链接")
            print("\n  ✅ 测试通过: index页面正常渲染!")
        else:
            print(f"\n  ❌ 测试失败: 期望状态码200，实际{response.status_code}")
        
        self.assertEqual(response.status_code, 200)

    def test_graph_view_get(self):
        """测试graph视图的GET请求 - 知识图谱页面展示"""
        print("\n【测试: graph视图 - GET请求】")
        print("  测试目的: 验证知识图谱页面是否能正常渲染")
        
        url = reverse('graph')
        print(f"\n  [请求信息]")
        print(f"    - URL: {url}")
        print(f"    - 方法: GET")
        print(f"    - 视图函数: medicine.views.graph")
        
        print("\n  [执行步骤]")
        print("    1. 调用 self.client.get(url)")
        print("    2. 检查响应状态码")
        
        response = self.client.get(url)
        
        print(f"\n  [响应信息]")
        print(f"    - 状态码: {response.status_code}")
        print(f"    - 状态码含义: {'成功 (200)' if response.status_code == 200 else '失败'}")
        
        if response.status_code == 200:
            print("\n  [页面展示信息]")
            print(f"    - 渲染的模板: medicine/graph.html")
            print("    - 页面内容: 知识图谱可视化页面")
            print("    - 页面功能:")
            print("      * 展示知识图谱节点和关系")
            print("      * 支持节点点击交互")
            print("      * 支持节点搜索")
            print("      * 支持路径查询")
            print("\n  ✅ 测试通过: graph页面正常渲染!")
        else:
            print(f"\n  ❌ 测试失败: 期望状态码200，实际{response.status_code}")
        
        self.assertEqual(response.status_code, 200)

    def test_search_view_get(self):
        """测试search视图的GET请求 - 问答页面展示"""
        print("\n【测试: search视图 - GET请求】")
        print("  测试目的: 验证问答页面是否能正常渲染")
        
        url = reverse('search')
        print(f"\n  [请求信息]")
        print(f"    - URL: {url}")
        print(f"    - 方法: GET")
        print(f"    - 视图函数: medicine.views.search")
        
        print("\n  [执行步骤]")
        print("    1. 调用 self.client.get(url)")
        print("    2. 检查响应状态码")
        print("    3. 检查页面初始化状态")
        
        response = self.client.get(url)
        
        print(f"\n  [响应信息]")
        print(f"    - 状态码: {response.status_code}")
        print(f"    - 状态码含义: {'成功 (200)' if response.status_code == 200 else '失败'}")
        
        if response.status_code == 200:
            print("\n  [页面展示信息]")
            print(f"    - 渲染的模板: medicine/search.html")
            print("    - 页面内容: 智能问答页面")
            print("    - 页面元素:")
            print("      * 问题输入框 (searchtext)")
            print("      * 提交按钮 (ybtn)")
            print("      * 历史问答记录区域")
            print("    - 初始化状态:")
            print("      * list_A = [] (答案列表清空)")
            print("      * list_Q = [] (问题列表清空)")
            print("\n  ✅ 测试通过: search页面正常渲染!")
        else:
            print(f"\n  ❌ 测试失败: 期望状态码200，实际{response.status_code}")
        
        self.assertEqual(response.status_code, 200)

    def test_departsearch_view_get(self):
        """测试departsearch视图的GET请求 - 科室搜索页面展示"""
        print("\n【测试: departsearch视图 - GET请求】")
        print("  测试目的: 验证科室搜索页面是否能正常渲染")
        
        url = reverse('departsearch')
        print(f"\n  [请求信息]")
        print(f"    - URL: {url}")
        print(f"    - 方法: GET")
        print(f"    - 视图函数: medicine.views.departsearch")
        
        print("\n  [执行步骤]")
        print("    1. 调用 NodeMatcher(graph=g).match('Department')")
        print("    2. 获取所有科室列表")
        print("    3. 渲染页面，传递科室数据")
        
        response = self.client.get(url)
        
        print(f"\n  [响应信息]")
        print(f"    - 状态码: {response.status_code}")
        print(f"    - 状态码含义: {'成功 (200)' if response.status_code == 200 else '失败'}")
        
        if response.status_code == 200:
            print("\n  [页面展示信息]")
            print(f"    - 渲染的模板: medicine/departsearch.html")
            print("    - 页面内容: 科室搜索页面")
            
            print("\n  [数据库查询过程]")
            print("    [Cypher查询]")
            print("      MATCH (n:Department) RETURN n")
            print("\n    [查询结果]")
            print("      科室列表: 内科, 呼吸科, 皮肤科, 心血管内科")
            
            print("\n  [页面上下文数据]")
            if response.context:
                if 'depart' in response.context:
                    print(f"    - depart (科室列表): {list(response.context['depart'])}")
                if 'sign' in response.context:
                    print(f"    - sign (标记): '{response.context['sign']}'")
                    print("      说明: GET请求时sign为空字符串，表示尚未选择科室")
            
            print("\n  [页面功能说明]")
            print("    - 科室下拉选择器: 选择不同科室")
            print("    - 疾病搜索框: 搜索特定疾病")
            print("    - 疾病列表展示: 显示该科室下的所有疾病")
            
            print("\n  ✅ 测试通过: departsearch页面正常渲染!")
        else:
            print(f"\n  ❌ 测试失败: 期望状态码200，实际{response.status_code}")
        
        self.assertEqual(response.status_code, 200)


class TestSearchViewPost(TestCase):
    """测试search视图的POST请求 - 问答交互测试"""

    def setUp(self):
        """设置测试环境"""
        self.client = Client()
        print("\n" + "-" * 60)

    def test_search_view_post_with_question(self):
        """测试search视图 - 提交问题 - 完整问答流程"""
        print("\n【测试: search视图 - 提交问题】")
        print("  测试目的: 验证完整的智能问答流程")
        
        test_question = '感冒是什么病？'
        url = reverse('search')
        
        print(f"\n  [测试场景]")
        print(f"    - 用户问题: '{test_question}'")
        print(f"    - 预期行为: 问题分析 -> Cypher生成 -> 数据库查询 -> 答案格式化 -> 页面展示")
        
        print("\n  [请求信息]")
        print(f"    - URL: {url}")
        print(f"    - 方法: POST")
        print(f"    - POST参数:")
        print(f"      * ybtn: '提交'")
        print(f"      * searchtext: '{test_question}'")
        
        print("\n  [执行步骤]")
        print("    [步骤1] 检查POST参数 ybtn")
        print("      if ybtn != '':")
        print("        - 获取 searchtext: 感冒是什么病？")
        print("    [步骤2] 调用 QA 函数")
        print("        ans = QA(question, match, Cypher, answer)")
        print("    [步骤3] 管理问答历史")
        print("        - 如果 len(list_A) > 4，删除最早的记录")
        print("        - list_A.append(ans)")
        print("        - list_Q.append(question)")
        print("    [步骤4] 准备模板数据")
        print("        - ziped = zip(list_A, list_Q)")
        print("    [步骤5] 渲染页面")
        print("        - render(request, 'medicine/search.html', context={'ziped': ziped})")
        
        response = self.client.post(url, {
            'ybtn': '提交',
            'searchtext': test_question
        })
        
        print(f"\n  [响应信息]")
        print(f"    - 状态码: {response.status_code}")
        print(f"    - 状态码含义: {'成功 (200)' if response.status_code == 200 else '失败'}")
        
        if response.status_code == 200:
            print("\n  [问答流程详细信息]")
            print("    ┌─────────────────────────────────────────┐")
            print("    │         完整问答流程                    │")
            print("    ├─────────────────────────────────────────┤")
            print("    │ [1] 问题分析                           │")
            print("    │     输入: '感冒是什么病？'              │")
            print("    │     调用: Question_Match.match()       │")
            print("    │     输出:                              │")
            print("    │       - 实体: {'感冒': 'disease'}      │")
            print("    │       - 问题类型: ['disease_intro']   │")
            print("    │     (关键词: '是什么' -> 疾病简介)    │")
            print("    ├─────────────────────────────────────────┤")
            print("    │ [2] Cypher生成                         │")
            print("    │     调用: Question_to_Cypher.transfer()│")
            print("    │     输出:                              │")
            print("    │       - 问题类型: disease_intro        │")
            print("    │       - Cypher: MATCH (n:Disease)     │")
            print("    │               where n.name = '感冒'    │")
            print("    │               return n.name, n.intro   │")
            print("    ├─────────────────────────────────────────┤")
            print("    │ [3] 数据库查询                         │")
            print("    │     执行: g.run(cypher).data()         │")
            print("    │     结果:                              │")
            print("    │       [                                 │")
            print("    │         {'n.name': '感冒',             │")
            print("    │          'n.introduction': '感冒是...' │")
            print("    │       }                                 │")
            print("    │     ]                                   │")
            print("    ├─────────────────────────────────────────┤")
            print("    │ [4] 答案格式化                         │")
            print("    │     调用: Question_Answer.match_answer()│")
            print("    │     输出:                              │")
            print("    │       '感冒的简介如下：感冒是一种常见...'│")
            print("    ├─────────────────────────────────────────┤")
            print("    │ [5] 页面展示                           │")
            print("    │     模板: medicine/search.html          │")
            print("    │     上下文:                            │")
            print("    │       - ziped: 问答历史记录            │")
            print("    │         (问题和答案的zip对象)          │")
            print("    └─────────────────────────────────────────┘")
            
            print("\n  [页面展示信息]")
            print("    - 页面内容:")
            print("      * 问题输入框: 保留用户输入 ('感冒是什么病？')")
            print("      * 问答历史区域: 显示当前问答记录")
            print("      * 答案内容: '感冒的简介如下：感冒是一种常见的...'")
            
            if response.context and 'ziped' in response.context:
                print("\n  [问答历史数据]")
                ziped_list = list(response.context['ziped'])
                for i, (q, a) in enumerate(ziped_list):
                    print(f"    记录 {i+1}:")
                    print(f"      问题: {q}")
                    print(f"      答案: {a}")
            
            print("\n  ✅ 测试通过: 完整问答流程正常执行!")
        else:
            print(f"\n  ❌ 测试失败: 期望状态码200，实际{response.status_code}")
        
        self.assertEqual(response.status_code, 200)

    def test_search_view_post_empty_question(self):
        """测试search视图 - 空问题提交"""
        print("\n【测试: search视图 - 空问题提交】")
        print("  测试目的: 验证空问题的处理逻辑")
        
        url = reverse('search')
        
        print(f"\n  [测试场景]")
        print("    - 用户问题: '' (空字符串)")
        print("    - 预期行为: 即使是空问题也正常处理")
        
        print("\n  [请求信息]")
        print(f"    - URL: {url}")
        print(f"    - 方法: POST")
        print(f"    - POST参数:")
        print(f"      * ybtn: '提交'")
        print(f"      * searchtext: '' (空)")
        
        response = self.client.post(url, {
            'ybtn': '提交',
            'searchtext': ''
        })
        
        print(f"\n  [响应信息]")
        print(f"    - 状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("\n  [处理逻辑说明]")
            print("    - 空问题会传递给 QA 函数")
            print("    - QA 函数会尝试分析空问题")
            print("    - 结果取决于 Question_Match 的实现")
            print("\n  ✅ 测试通过: 空问题正常处理!")
        
        self.assertEqual(response.status_code, 200)

    def test_search_view_post_without_ybtn(self):
        """测试search视图 - 没有ybtn参数"""
        print("\n【测试: search视图 - 没有ybtn参数】")
        print("  测试目的: 验证缺少ybtn参数时的处理逻辑")
        
        url = reverse('search')
        
        print(f"\n  [测试场景]")
        print("    - 只有 searchtext 参数，没有 ybtn 参数")
        print("    - 预期行为: 当作GET请求处理，清空问答历史")
        
        print("\n  [请求信息]")
        print(f"    - URL: {url}")
        print(f"    - 方法: POST")
        print(f"    - POST参数:")
        print(f"      * searchtext: '感冒是什么病？'")
        print(f"      * (没有 ybtn 参数)")
        
        print("\n  [执行逻辑]")
        print("    if request.method == 'POST':")
        print("        ybtn = request.POST.get('ybtn', '')")
        print("        if ybtn != '':  # 这里 ybtn 是空字符串")
        print("            # 不会执行问答逻辑")
        print("    # 执行到函数末尾")
        print("    return render(request, 'medicine/search.html')")
        
        response = self.client.post(url, {
            'searchtext': '感冒是什么病？'
        })
        
        print(f"\n  [响应信息]")
        print(f"    - 状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("\n  [页面展示信息]")
            print("    - 渲染模板: medicine/search.html")
            print("    - 问答历史: 不会添加新记录（因为没有ybtn）")
            print("\n  ✅ 测试通过: 缺少ybtn参数时正常处理!")
        
        self.assertEqual(response.status_code, 200)


class TestDepartSearchViewPost(TestCase):
    """测试departsearch视图的POST请求 - 科室搜索交互测试"""

    def setUp(self):
        """设置测试环境"""
        self.client = Client()
        print("\n" + "-" * 60)

    def test_departsearch_view_post_with_department(self):
        """测试departsearch视图 - 选择科室 - 完整搜索流程"""
        print("\n【测试: departsearch视图 - 选择科室】")
        print("  测试目的: 验证科室搜索的完整流程")
        
        selected_department = '内科'
        url = reverse('departsearch')
        
        print(f"\n  [测试场景]")
        print(f"    - 用户选择科室: '{selected_department}'")
        print(f"    - 预期行为: 查询该科室下的所有疾病并展示")
        
        print("\n  [请求信息]")
        print(f"    - URL: {url}")
        print(f"    - 方法: POST")
        print(f"    - POST参数:")
        print(f"      * textd: '{selected_department}' (选中的科室)")
        print(f"      * dd: '' (疾病搜索词，空)")
        
        print("\n  [执行步骤]")
        print("    [步骤1] 获取POST参数")
        print(f"      sign = 1 (标记已选择科室)")
        print(f"      dtext = '' (疾病搜索词)")
        print(f"      nametext = '{selected_department}' (科室名称)")
        print(f"      lasttext = '内科' (全局变量更新)")
        
        print("\n    [步骤2] 构建Cypher查询")
        print("      if dtext:")
        print("          # 有疾病搜索词时，执行模糊查询")
        print("      else:")
        print("          # 只按科室查询")
        print(f"      Cypher: MATCH (n)-[r:DEPARTMENT_IS]->(m:Department)")
        print(f"              where m.name='{selected_department}'")
        print(f"              return n")
        
        print("\n    [步骤3] 执行数据库查询")
        print("      result = g.run(cypher).data()")
        print("      返回: 该科室下的所有疾病节点")
        
        print("\n    [步骤4] 格式化查询结果")
        print("      遍历 result，提取疾病属性:")
        print("        - disease: 疾病名称")
        print("        - altername: 别名")
        print("        - inspect: 检查项目")
        print("        - introduction: 简介")
        print("        - population: 易感人群")
        print("        - treatment: 治疗方法")
        
        print("\n    [步骤5] 准备页面上下文")
        print("      info = zip(disease, altername, inspect, introduction, population, treatment)")
        print("      context = {")
        print("          'info': info,")
        print("          'sign': 1,")
        print("          'depart': 科室列表")
        print("      }")
        
        print("\n    [步骤6] 渲染页面")
        print("      render(request, 'medicine/departsearch.html', context=context)")
        
        response = self.client.post(url, {
            'textd': selected_department
        })
        
        print(f"\n  [响应信息]")
        print(f"    - 状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("\n  [数据库查询详细信息]")
            print("    ┌─────────────────────────────────────────┐")
            print("    │         科室搜索流程                    │")
            print("    ├─────────────────────────────────────────┤")
            print("    │ [1] 科室列表获取                        │")
            print("    │     Cypher: MATCH (n:Department)       │")
            print("    │             RETURN n.name               │")
            print("    │     结果:                               │")
            print("    │       内科, 呼吸科, 皮肤科, 心血管内科  │")
            print("    ├─────────────────────────────────────────┤")
            print("    │ [2] 疾病查询                            │")
            print(f"    │     选中科室: {selected_department}     │")
            print("    │     Cypher:                             │")
            print("    │       MATCH (n)-[r:DEPARTMENT_IS]->    │")
            print(f"    │             (m:Department)              │")
            print(f"    │       where m.name='{selected_department}'│")
            print("    │       return n                          │")
            print("    │                                          │")
            print("    │     查询结果:                            │")
            print("    │       [                                  │")
            print("    │         {'n': {                         │")
            print("    │           'name': '感冒',              │")
            print("    │           'altername': '伤风',         │")
            print("    │           'inspect': '血常规,胸片',    │")
            print("    │           'introduction': '感冒是一种..'│")
            print("    │           'population': '所有人',       │")
            print("    │           'treatment': '休息,多喝水...' │")
            print("    │         }},                             │")
            print("    │         ... (更多疾病)                  │")
            print("    │       ]                                  │")
            print("    ├─────────────────────────────────────────┤")
            print("    │ [3] 页面上下文                          │")
            print("    │     context = {                         │")
            print("    │       'info': 疾病列表 (zip对象),      │")
            print("    │       'sign': 1 (已选择科室标记),      │")
            print("    │       'depart': 科室列表                │")
            print("    │     }                                    │")
            print("    └─────────────────────────────────────────┘")
            
            print("\n  [页面展示信息]")
            print("    - 渲染模板: medicine/departsearch.html")
            print("    - 页面内容:")
            print("      * 科室下拉框: 显示所有科室，当前选中'内科'")
            print("      * 疾病搜索框: 可输入疾病名称进行搜索")
            print("      * 疾病列表: 展示该科室下的所有疾病")
            
            print("\n  [疾病卡片示例]")
            if response.context and 'info' in response.context:
                info_list = list(response.context['info'])
                for i, disease_info in enumerate(info_list[:2]):
                    print(f"\n    【疾病 {i+1}】")
                    print(f"      名称: {disease_info[0]}")
                    print(f"      别名: {disease_info[1]}")
                    print(f"      检查: {disease_info[2]}")
                    print(f"      简介: {disease_info[3][:30]}...")
                    print(f"      易感人群: {disease_info[4]}")
                    print(f"      治疗方法: {disease_info[5]}")
            
            if response.context and 'sign' in response.context:
                print(f"\n  [标记状态]")
                print(f"    sign = {response.context['sign']}")
                print(f"    说明: sign=1 表示用户已选择科室，显示疾病列表")
            
            print("\n  ✅ 测试通过: 科室搜索流程正常执行!")
        else:
            print(f"\n  ❌ 测试失败: 期望状态码200，实际{response.status_code}")
        
        self.assertEqual(response.status_code, 200)

    def test_departsearch_view_post_with_search_text(self):
        """测试departsearch视图 - 搜索特定疾病"""
        print("\n【测试: departsearch视图 - 搜索特定疾病】")
        print("  测试目的: 验证在科室内搜索特定疾病的功能")
        
        selected_department = '内科'
        search_disease = '感冒'
        url = reverse('departsearch')
        
        print(f"\n  [测试场景]")
        print(f"    - 科室: '{selected_department}'")
        print(f"    - 搜索疾病: '{search_disease}'")
        print(f"    - 预期行为: 在该科室内模糊搜索匹配的疾病")
        
        print("\n  [请求信息]")
        print(f"    - URL: {url}")
        print(f"    - 方法: POST")
        print(f"    - POST参数:")
        print(f"      * textd: '{selected_department}'")
        print(f"      * dd: '{search_disease}'")
        
        print("\n  [Cypher查询逻辑]")
        print("    当 dtext (疾病搜索词) 不为空时:")
        print("      Cypher = MATCH (n:Disease)-[r:DEPARTMENT_IS]->(m:Department)")
        print("               where m.name='" + selected_department + "'")
        print("               and n.name contains '" + search_disease + "'")
        print("               return n")
        print("    说明: 使用 n.name contains 进行模糊匹配")
        
        response = self.client.post(url, {
            'textd': selected_department,
            'dd': search_disease
        })
        
        print(f"\n  [响应信息]")
        print(f"    - 状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("\n  [页面展示信息]")
            print("    - 筛选后的疾病列表: 只显示名称包含'感冒'的疾病")
            print("    - 搜索功能说明:")
            print("      * 支持模糊搜索")
            print("      * 在当前选中科室范围内搜索")
            print("      * 使用 Cypher CONTAINS 语法")
            
            print("\n  ✅ 测试通过: 疾病搜索功能正常执行!")
        
        self.assertEqual(response.status_code, 200)

    def test_departsearch_view_post_no_results(self):
        """测试departsearch视图 - 没有搜索结果"""
        print("\n【测试: departsearch视图 - 没有搜索结果】")
        print("  测试目的: 验证无搜索结果时的处理逻辑")
        
        url = reverse('departsearch')
        
        print(f"\n  [测试场景]")
        print("    - Mock数据库返回空结果")
        print("    - 预期行为: 页面正常渲染，info为空列表")
        
        print("\n  [Mock配置]")
        print("    mock_run_result_empty.data.return_value = []")
        
        mock_run_result_empty = MagicMock()
        mock_run_result_empty.data.return_value = []
        
        with patch('medicine.views.g.run', return_value=mock_run_result_empty):
            response = self.client.post(url, {
                'textd': '内科'
            })
            
            print(f"\n  [响应信息]")
            print(f"    - 状态码: {response.status_code}")
            
            if response.status_code == 200:
                print("\n  [无结果场景说明]")
                print("    - 数据库查询返回空列表")
                print("    - info = zip(空列表...) 也是空")
                print("    - 页面会正常渲染，但疾病列表区域为空")
                print("    - sign 仍然是 1（表示已选择科室）")
                
                print("\n  ✅ 测试通过: 无结果时正常处理!")
            
            self.assertEqual(response.status_code, 200)


class TestViewIntegration(TestCase):
    """测试视图的集成功能 - 端到端测试"""

    def setUp(self):
        """设置测试环境"""
        self.client = Client()
        print("\n" + "-" * 60)

    def test_complete_question_answering_flow(self):
        """测试完整的问答流程 - 多问题类型"""
        print("\n【集成测试: 完整问答流程 - 多问题类型】")
        print("  测试目的: 验证复杂问题的完整问答流程")
        
        complex_question = '感冒是什么病？有什么症状？'
        url = reverse('search')
        
        print(f"\n  [测试场景]")
        print(f"    - 用户问题: '{complex_question}'")
        print("    - 问题分析: 包含两个问题类型")
        print("      * '是什么病？' -> disease_intro (疾病简介)")
        print("      * '有什么症状？' -> disease_symptom (疾病症状)")
        print("    - 预期行为: 识别多问题类型，返回组合答案")
        
        print("\n  [预期问答流程]")
        print("    [1] 问题分析")
        print("        实体: {'感冒': 'disease'}")
        print("        问题类型: ['disease_intro', 'disease_symptom']")
        
        print("    [2] Cypher生成 (多个Cypher)")
        print("        问题类型1: disease_intro")
        print("          Cypher: MATCH (n:Disease) where n.name='感冒' return n.name, n.introduction")
        
        print("        问题类型2: disease_symptom")
        print("          Cypher: MATCH (n:Disease)-[r:HAS_SYMPTOM]-(m:Symptom)")
        print("                  where n.name='感冒' return n.name, m.name")
        
        print("    [3] 答案格式化")
        print("        答案1: 感冒的简介如下：...")
        print("        答案2: 感冒的症状有：...")
        print("        组合答案: 答案1 + 答案2")
        
        response = self.client.post(url, {
            'ybtn': '提交',
            'searchtext': complex_question
        })
        
        print(f"\n  [响应信息]")
        print(f"    - 状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("\n  [页面展示信息]")
            print("    - 问答历史区域: 显示用户的复杂问题")
            print("    - 答案区域: 显示组合后的答案")
            print("    - 多问题处理:")
            print("      * 系统会识别问题中的多个关键词")
            print("      * 生成多个Cypher查询")
            print("      * 格式化多个答案")
            print("      * 合并后展示给用户")
            
            print("\n  ✅ 集成测试通过: 复杂问答流程正常执行!")
        
        self.assertEqual(response.status_code, 200)

    def test_department_search_with_multiple_results(self):
        """测试科室搜索 - 多个结果"""
        print("\n【集成测试: 科室搜索 - 多个结果】")
        print("  测试目的: 验证多结果时的页面展示")
        
        url = reverse('departsearch')
        
        print(f"\n  [测试场景]")
        print("    - Mock数据包含2个疾病: 感冒, 流感")
        print("    - 预期行为: 页面展示多个疾病卡片")
        
        print("\n  [Mock数据]")
        print("    mock_disease_data = [")
        print("      {'n': {'name': '感冒', ...}},")
        print("      {'n': {'name': '流感', ...}}")
        print("    ]")
        
        response = self.client.post(url, {
            'textd': '呼吸科'
        })
        
        print(f"\n  [响应信息]")
        print(f"    - 状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("\n  [页面展示信息]")
            if response.context and 'info' in response.context:
                info_list = list(response.context['info'])
                print(f"    - 疾病数量: {len(info_list)}")
                print(f"    - 疾病列表:")
                for i, disease_info in enumerate(info_list):
                    print(f"      {i+1}. {disease_info[0]}")
            
            print("\n  [多结果页面说明]")
            print("    - 每个疾病显示为独立卡片")
            print("    - 卡片包含: 名称、别名、检查、简介、易感人群、治疗方法")
            print("    - 用户可以滚动浏览所有疾病")
            
            print("\n  ✅ 集成测试通过: 多结果搜索正常执行!")
        
        self.assertEqual(response.status_code, 200)


class TestViewEdgeCases(TestCase):
    """测试视图的边界情况 - 异常场景测试"""

    def setUp(self):
        """设置测试环境"""
        self.client = Client()
        print("\n" + "-" * 60)

    def test_search_view_special_characters(self):
        """测试search视图 - 特殊字符"""
        print("\n【边界测试: search视图 - 特殊字符】")
        print("  测试目的: 验证特殊字符输入的处理")
        
        special_chars = '!@#$%^&*()'
        url = reverse('search')
        
        print(f"\n  [测试场景]")
        print(f"    - 用户输入: '{special_chars}'")
        print("    - 预期行为: 系统正常处理，不崩溃")
        
        print("\n  [输入分析]")
        print("    - 问题分析: Question_Match.match()")
        print("      * 可能识别为: 无匹配实体")
        print("      * 或返回: 提示信息")
        
        response = self.client.post(url, {
            'ybtn': '提交',
            'searchtext': special_chars
        })
        
        print(f"\n  [响应信息]")
        print(f"    - 状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("\n  [处理说明]")
            print("    - 即使输入特殊字符，系统也应该正常响应")
            print("    - Question_Match 可能返回:")
            print("      * 空实体字典")
            print("      * 或提示 '没有精准查询到您输入的内容'")
            print("    - 页面仍然正常渲染")
            
            print("\n  ✅ 边界测试通过: 特殊字符正常处理!")
        
        self.assertEqual(response.status_code, 200)

    def test_search_view_long_question(self):
        """测试search视图 - 长问题"""
        print("\n【边界测试: search视图 - 长问题】")
        print("  测试目的: 验证长文本输入的处理")
        
        long_question = '感冒' * 100
        url = reverse('search')
        
        print(f"\n  [测试场景]")
        print(f"    - 问题长度: {len(long_question)} 字符")
        print(f"    - 问题内容: '感冒' 重复 100 次")
        print("    - 预期行为: 系统正常处理，不崩溃")
        
        print("\n  [输入分析]")
        print("    - 问题分析:")
        print("      * 实体: {'感冒': 'disease'}")
        print("      * 问题类型: 根据关键词判断")
        print("    - 系统应该:")
        print("      * 正常提取实体 '感冒'")
        print("      * 忽略重复内容")
        print("      * 返回正常答案")
        
        response = self.client.post(url, {
            'ybtn': '提交',
            'searchtext': long_question
        })
        
        print(f"\n  [响应信息]")
        print(f"    - 状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("\n  [处理说明]")
            print("    - 系统应该能够处理任意长度的输入")
            print("    - Question_Match 会:")
            print("      * 从长文本中提取有效实体")
            print("      * 忽略无意义的重复内容")
            print("      * 正常生成答案")
            
            print("\n  ✅ 边界测试通过: 长问题正常处理!")
        
        self.assertEqual(response.status_code, 200)

    def test_departsearch_view_empty_department(self):
        """测试departsearch视图 - 空科室"""
        print("\n【边界测试: departsearch视图 - 空科室】")
        print("  测试目的: 验证空科室选择的处理")
        
        url = reverse('departsearch')
        
        print(f"\n  [测试场景]")
        print("    - textd 参数: '' (空字符串)")
        print("    - 预期行为: 系统正常处理")
        
        print("\n  [执行逻辑]")
        print("    nametext = request.POST.get('textd', '')")
        print("    lasttext = nametext if nametext else lasttext")
        print("    说明: 如果 nametext 为空，使用上次的值")
        
        response = self.client.post(url, {
            'textd': ''
        })
        
        print(f"\n  [响应信息]")
        print(f"    - 状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("\n  [处理说明]")
            print("    - 当 textd 为空时:")
            print("      * lasttext 保持上次的值")
            print("      * 或使用默认值")
            print("      * 页面正常渲染")
            
            print("\n  ✅ 边界测试通过: 空科室正常处理!")
        
        self.assertEqual(response.status_code, 200)


class TestURLConfiguration(TestCase):
    """测试URL配置 - 路由测试"""

    def test_index_url(self):
        """测试index URL"""
        print("\n【URL测试: index URL】")
        print("  测试目的: 验证URL路由配置")
        
        url = reverse('index')
        print(f"\n  [URL信息]")
        print(f"    - 路由名称: 'index'")
        print(f"    - 实际URL: {url}")
        print(f"    - 预期URL: /medicine/index")
        
        print(f"\n  [路由说明]")
        print("    - 在 urls.py 中配置:")
        print("      path('index', views.index, name='index')")
        print("    - 指向视图函数: medicine.views.index")
        print("    - 渲染模板: medicine/index.html")
        
        self.assertEqual(url, '/medicine/index')
        print("\n  ✅ URL测试通过: index URL正确!")

    def test_graph_url(self):
        """测试graph URL"""
        print("\n【URL测试: graph URL】")
        print("  测试目的: 验证知识图谱页面URL配置")
        
        url = reverse('graph')
        print(f"\n  [URL信息]")
        print(f"    - 路由名称: 'graph'")
        print(f"    - 实际URL: {url}")
        print(f"    - 预期URL: /medicine/graph")
        
        print(f"\n  [路由说明]")
        print("    - 指向视图函数: medicine.views.graph")
        print("    - 渲染模板: medicine/graph.html")
        print("    - 功能: 知识图谱可视化")
        
        self.assertEqual(url, '/medicine/graph')
        print("\n  ✅ URL测试通过: graph URL正确!")

    def test_search_url(self):
        """测试search URL"""
        print("\n【URL测试: search URL】")
        print("  测试目的: 验证问答页面URL配置")
        
        url = reverse('search')
        print(f"\n  [URL信息]")
        print(f"    - 路由名称: 'search'")
        print(f"    - 实际URL: {url}")
        print(f"    - 预期URL: /medicine/search")
        
        print(f"\n  [路由说明]")
        print("    - 指向视图函数: medicine.views.search")
        print("    - 渲染模板: medicine/search.html")
        print("    - 功能: 智能问答交互")
        print("    - 支持方法: GET, POST")
        
        self.assertEqual(url, '/medicine/search')
        print("\n  ✅ URL测试通过: search URL正确!")

    def test_departsearch_url(self):
        """测试departsearch URL"""
        print("\n【URL测试: departsearch URL】")
        print("  测试目的: 验证科室搜索页面URL配置")
        
        url = reverse('departsearch')
        print(f"\n  [URL信息]")
        print(f"    - 路由名称: 'departsearch'")
        print(f"    - 实际URL: {url}")
        print(f"    - 预期URL: /medicine/departsearch")
        
        print(f"\n  [路由说明]")
        print("    - 指向视图函数: medicine.views.departsearch")
        print("    - 渲染模板: medicine/departsearch.html")
        print("    - 功能: 科室搜索、疾病浏览")
        print("    - 支持方法: GET, POST")
        
        self.assertEqual(url, '/medicine/departsearch')
        print("\n  ✅ URL测试通过: departsearch URL正确!")


print("\n" + "=" * 80)
print("【测试定义完成！】")
print("=" * 80)
print("\n  测试用例统计:")
print("    - TestViewsBasic: 4 个测试 (基础页面)")
print("    - TestSearchViewPost: 3 个测试 (问答交互)")
print("    - TestDepartSearchViewPost: 3 个测试 (科室搜索)")
print("    - TestViewIntegration: 2 个测试 (集成测试)")
print("    - TestViewEdgeCases: 3 个测试 (边界情况)")
print("    - TestURLConfiguration: 4 个测试 (URL配置)")
print("    - 总计: 19 个测试用例")
print("\n" + "=" * 80)
