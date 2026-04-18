import os
import sys
from unittest.mock import Mock, patch, MagicMock

mock_ahocorasick = MagicMock()
mock_ahocorasick.Automaton = MagicMock
sys.modules['ahocorasick'] = mock_ahocorasick

mock_jieba = MagicMock()
mock_jieba.load_userdict = MagicMock()
mock_jieba.cut = MagicMock(return_value=[])
mock_jieba.posseg = MagicMock()
mock_jieba.posseg.cut = MagicMock(return_value=[])
sys.modules['jieba'] = mock_jieba
sys.modules['jieba.posseg'] = mock_jieba.posseg

mock_sentence_transformers = MagicMock()
mock_sentence_transformers.SentenceTransformer = MagicMock
sys.modules['sentence_transformers'] = mock_sentence_transformers

mock_scipy = MagicMock()
mock_scipy.spatial = MagicMock()
mock_scipy.spatial.distance = MagicMock()
sys.modules['scipy'] = mock_scipy
sys.modules['scipy.spatial'] = mock_scipy.spatial
sys.modules['scipy.spatial.distance'] = mock_scipy.spatial.distance

mock_pandas = MagicMock()
sys.modules['pandas'] = mock_pandas

mock_run_result = MagicMock()
mock_run_result.data.return_value = [
    {'n': {'name': '感冒', 'altername': '伤风', 'inspect': '血常规', 
           'introduction': '常见疾病', 'population': '所有人', 'treatment': '休息'}},
    {'n': {'name': '流感', 'altername': '流行性感冒', 'inspect': '病毒检测', 
           'introduction': '病毒性疾病', 'population': '所有人', 'treatment': '抗病毒治疗'}}
]

mock_graph_instance = MagicMock()
mock_graph_instance.run.return_value = mock_run_result

mock_graph_class = MagicMock(return_value=mock_graph_instance)
mock_node_class = MagicMock
mock_relationship_class = MagicMock

class MockNode:
    def __init__(self, name):
        self._name = name
    
    def __getitem__(self, key):
        if key == 'name':
            return self._name
        return None

mock_node_matcher_instance = MagicMock()
mock_node_matcher_instance.match.return_value = [
    MockNode('内科'),
    MockNode('呼吸科'),
    MockNode('皮肤科'),
    MockNode('心血管内科')
]

mock_node_matcher_class = MagicMock(return_value=mock_node_matcher_instance)

mock_py2neo = MagicMock()
mock_py2neo.Graph = mock_graph_class
mock_py2neo.Node = mock_node_class
mock_py2neo.Relationship = mock_relationship_class
mock_py2neo.NodeMatcher = mock_node_matcher_class
sys.modules['py2neo'] = mock_py2neo

mock_Question_Match_instance = MagicMock()
mock_Question_Match_instance.match.return_value = (
    {'word_dict': {'感冒': 'disease'}, 'question_types': ['disease_intro']},
    ''
)

mock_Question_Match = MagicMock(return_value=mock_Question_Match_instance)

mock_Question_to_Cypher_instance = MagicMock()
mock_Question_to_Cypher_instance.transfer.return_value = [
    {'question_type': 'disease_intro', 'match': ['MATCH query']}
]

mock_Question_to_Cypher = MagicMock(return_value=mock_Question_to_Cypher_instance)

mock_Question_Answer_instance = MagicMock()
mock_Question_Answer_instance.match_answer.return_value = [
    '感冒是一种常见的呼吸道疾病。'
]

mock_Question_Answer = MagicMock(return_value=mock_Question_Answer_instance)

def mock_QA(question, match, Cypher, answer):
    return '感冒的简介如下：这是一种常见的呼吸道疾病。'

mock_question_match_module = MagicMock()
mock_question_match_module.Question_Match = mock_Question_Match
mock_question_match_module.QA = mock_QA
sys.modules['medicine.searchqa.question_match'] = mock_question_match_module

mock_question_cypher_module = MagicMock()
mock_question_cypher_module.Question_to_Cypher = mock_Question_to_Cypher
sys.modules['medicine.searchqa.question_cypher'] = mock_question_cypher_module

mock_question_answer_module = MagicMock()
mock_question_answer_module.Question_Answer = mock_Question_Answer
sys.modules['medicine.searchqa.question_answer'] = mock_question_answer_module

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'webnew.settings')

import django
django.setup()

from django.conf import settings
settings.ALLOWED_HOSTS = ['*']
settings.DEBUG = True

from django.test import TestCase, Client
from django.urls import reverse


class TestViewsBasic(TestCase):
    """测试视图的基本功能"""

    def setUp(self):
        """设置测试环境"""
        self.client = Client()

    def test_index_view_get(self):
        """测试index视图的GET请求"""
        response = self.client.get(reverse('index'))
        
        self.assertEqual(response.status_code, 200)

    def test_graph_view_get(self):
        """测试graph视图的GET请求"""
        response = self.client.get(reverse('graph'))
        
        self.assertEqual(response.status_code, 200)

    def test_search_view_get(self):
        """测试search视图的GET请求"""
        response = self.client.get(reverse('search'))
        
        self.assertEqual(response.status_code, 200)

    def test_departsearch_view_get(self):
        """测试departsearch视图的GET请求"""
        response = self.client.get(reverse('departsearch'))
        
        self.assertEqual(response.status_code, 200)


class TestSearchViewPost(TestCase):
    """测试search视图的POST请求"""

    def setUp(self):
        """设置测试环境"""
        self.client = Client()

    def test_search_view_post_with_question(self):
        """测试search视图 - 提交问题"""
        response = self.client.post(reverse('search'), {
            'ybtn': '提交',
            'searchtext': '感冒是什么病？'
        })
        
        self.assertEqual(response.status_code, 200)

    def test_search_view_post_empty_question(self):
        """测试search视图 - 空问题"""
        response = self.client.post(reverse('search'), {
            'ybtn': '提交',
            'searchtext': ''
        })
        
        self.assertEqual(response.status_code, 200)

    def test_search_view_post_without_ybtn(self):
        """测试search视图 - 没有ybtn参数"""
        response = self.client.post(reverse('search'), {
            'searchtext': '感冒是什么病？'
        })
        
        self.assertEqual(response.status_code, 200)


class TestDepartSearchViewPost(TestCase):
    """测试departsearch视图的POST请求"""

    def setUp(self):
        """设置测试环境"""
        self.client = Client()

    def test_departsearch_view_post_with_department(self):
        """测试departsearch视图 - 选择科室"""
        response = self.client.post(reverse('departsearch'), {
            'textd': '内科'
        })
        
        self.assertEqual(response.status_code, 200)

    def test_departsearch_view_post_with_search_text(self):
        """测试departsearch视图 - 搜索特定疾病"""
        response = self.client.post(reverse('departsearch'), {
            'textd': '内科',
            'dd': '感冒'
        })
        
        self.assertEqual(response.status_code, 200)

    def test_departsearch_view_post_no_results(self):
        """测试departsearch视图 - 没有搜索结果"""
        mock_run_result_empty = MagicMock()
        mock_run_result_empty.data.return_value = []
        
        with patch('medicine.views.g.run', return_value=mock_run_result_empty):
            response = self.client.post(reverse('departsearch'), {
                'textd': '内科'
            })
            
            self.assertEqual(response.status_code, 200)


class TestViewIntegration(TestCase):
    """测试视图的集成功能"""

    def setUp(self):
        """设置测试环境"""
        self.client = Client()

    def test_complete_question_answering_flow(self):
        """测试完整的问答流程"""
        response = self.client.post(reverse('search'), {
            'ybtn': '提交',
            'searchtext': '感冒是什么病？有什么症状？'
        })
        
        self.assertEqual(response.status_code, 200)

    def test_department_search_with_multiple_results(self):
        """测试科室搜索 - 多个结果"""
        response = self.client.post(reverse('departsearch'), {
            'textd': '呼吸科'
        })
        
        self.assertEqual(response.status_code, 200)


class TestViewEdgeCases(TestCase):
    """测试视图的边界情况"""

    def setUp(self):
        """设置测试环境"""
        self.client = Client()

    def test_search_view_special_characters(self):
        """测试search视图 - 特殊字符"""
        response = self.client.post(reverse('search'), {
            'ybtn': '提交',
            'searchtext': '!@#$%^&*()'
        })
        
        self.assertEqual(response.status_code, 200)

    def test_search_view_long_question(self):
        """测试search视图 - 长问题"""
        long_question = '感冒' * 100
        
        response = self.client.post(reverse('search'), {
            'ybtn': '提交',
            'searchtext': long_question
        })
        
        self.assertEqual(response.status_code, 200)

    def test_departsearch_view_empty_department(self):
        """测试departsearch视图 - 空科室"""
        response = self.client.post(reverse('departsearch'), {
            'textd': ''
        })
        
        self.assertEqual(response.status_code, 200)


class TestURLConfiguration(TestCase):
    """测试URL配置"""

    def test_index_url(self):
        """测试index URL"""
        url = reverse('index')
        self.assertEqual(url, '/medicine/index')

    def test_graph_url(self):
        """测试graph URL"""
        url = reverse('graph')
        self.assertEqual(url, '/medicine/graph')

    def test_search_url(self):
        """测试search URL"""
        url = reverse('search')
        self.assertEqual(url, '/medicine/search')

    def test_departsearch_url(self):
        """测试departsearch URL"""
        url = reverse('departsearch')
        self.assertEqual(url, '/medicine/departsearch')
