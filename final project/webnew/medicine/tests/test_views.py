import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'webnew.settings')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
django.setup()

from django.test import TestCase, Client
from django.urls import reverse
from unittest.mock import Mock, patch, MagicMock


class TestViewsBasic(TestCase):
    """测试视图的基本功能"""

    def setUp(self):
        """设置测试环境"""
        self.client = Client()

    def test_index_view_get(self):
        """测试index视图的GET请求"""
        with patch('medicine.views.Graph', MagicMock()):
            with patch('medicine.views.Question_Match', MagicMock()):
                with patch('medicine.views.Question_to_Cypher', MagicMock()):
                    with patch('medicine.views.Question_Answer', MagicMock()):
                        response = self.client.get(reverse('index'))
                        
                        self.assertEqual(response.status_code, 200)
                        self.assertTemplateUsed(response, 'medicine/index.html')

    def test_graph_view_get(self):
        """测试graph视图的GET请求"""
        with patch('medicine.views.Graph', MagicMock()):
            with patch('medicine.views.Question_Match', MagicMock()):
                with patch('medicine.views.Question_to_Cypher', MagicMock()):
                    with patch('medicine.views.Question_Answer', MagicMock()):
                        response = self.client.get(reverse('graph'))
                        
                        self.assertEqual(response.status_code, 200)
                        self.assertTemplateUsed(response, 'medicine/graph.html')

    def test_search_view_get(self):
        """测试search视图的GET请求"""
        with patch('medicine.views.Graph', MagicMock()):
            with patch('medicine.views.Question_Match', MagicMock()):
                with patch('medicine.views.Question_to_Cypher', MagicMock()):
                    with patch('medicine.views.Question_Answer', MagicMock()):
                        response = self.client.get(reverse('search'))
                        
                        self.assertEqual(response.status_code, 200)
                        self.assertTemplateUsed(response, 'medicine/search.html')

    def test_departsearch_view_get(self):
        """测试departsearch视图的GET请求"""
        mock_graph = MagicMock()
        mock_node_matcher = MagicMock()
        mock_node_matcher.match.return_value = []
        
        with patch('medicine.views.Graph', return_value=mock_graph):
            with patch('medicine.views.NodeMatcher', return_value=mock_node_matcher):
                with patch('medicine.views.Question_Match', MagicMock()):
                    with patch('medicine.views.Question_to_Cypher', MagicMock()):
                        with patch('medicine.views.Question_Answer', MagicMock()):
                            response = self.client.get(reverse('departsearch'))
                            
                            self.assertEqual(response.status_code, 200)
                            self.assertTemplateUsed(response, 'medicine/departsearch.html')
                            self.assertIn('depart', response.context)
                            self.assertEqual(response.context['sign'], '')


class TestSearchViewPost(TestCase):
    """测试search视图的POST请求"""

    def setUp(self):
        """设置测试环境"""
        self.client = Client()

    def test_search_view_post_with_question(self):
        """测试search视图 - 提交问题"""
        mock_match = MagicMock()
        mock_match.match.return_value = ({'word_dict': {'感冒': 'disease'}, 'question_types': ['disease_intro']}, '')
        
        mock_cypher = MagicMock()
        mock_cypher.transfer.return_value = [{'question_type': 'disease_intro', 'match': ['MATCH query']}]
        
        mock_answer = MagicMock()
        mock_answer.match_answer.return_value = ['感冒是一种常见的呼吸道疾病。']
        
        with patch('medicine.views.Graph', MagicMock()):
            with patch('medicine.views.Question_Match', return_value=mock_match):
                with patch('medicine.views.Question_to_Cypher', return_value=mock_cypher):
                    with patch('medicine.views.Question_Answer', return_value=mock_answer):
                        response = self.client.post(reverse('search'), {
                            'ybtn': '提交',
                            'searchtext': '感冒是什么病？'
                        })
                        
                        self.assertEqual(response.status_code, 200)
                        self.assertTemplateUsed(response, 'medicine/search.html')
                        self.assertIn('ziped', response.context)

    def test_search_view_post_empty_question(self):
        """测试search视图 - 空问题"""
        with patch('medicine.views.Graph', MagicMock()):
            with patch('medicine.views.Question_Match', MagicMock()):
                with patch('medicine.views.Question_to_Cypher', MagicMock()):
                    with patch('medicine.views.Question_Answer', MagicMock()):
                        response = self.client.post(reverse('search'), {
                            'ybtn': '提交',
                            'searchtext': ''
                        })
                        
                        self.assertEqual(response.status_code, 200)

    def test_search_view_post_without_ybtn(self):
        """测试search视图 - 没有ybtn参数"""
        with patch('medicine.views.Graph', MagicMock()):
            with patch('medicine.views.Question_Match', MagicMock()):
                with patch('medicine.views.Question_to_Cypher', MagicMock()):
                    with patch('medicine.views.Question_Answer', MagicMock()):
                        response = self.client.post(reverse('search'), {
                            'searchtext': '感冒是什么病？'
                        })
                        
                        self.assertEqual(response.status_code, 200)
                        self.assertTemplateUsed(response, 'medicine/search.html')


class TestDepartSearchViewPost(TestCase):
    """测试departsearch视图的POST请求"""

    def setUp(self):
        """设置测试环境"""
        self.client = Client()

    def test_departsearch_view_post_with_department(self):
        """测试departsearch视图 - 选择科室"""
        mock_graph = MagicMock()
        mock_graph.run.return_value.data.return_value = [
            {'n': {'name': '感冒', 'altername': '伤风', 'inspect': '血常规', 
                   'introduction': '常见疾病', 'population': '所有人', 'treatment': '休息'}}
        ]
        
        mock_node_matcher = MagicMock()
        mock_node_matcher.match.return_value = [{'name': '内科'}, {'name': '呼吸科'}]
        
        with patch('medicine.views.Graph', return_value=mock_graph):
            with patch('medicine.views.NodeMatcher', return_value=mock_node_matcher):
                with patch('medicine.views.Question_Match', MagicMock()):
                    with patch('medicine.views.Question_to_Cypher', MagicMock()):
                        with patch('medicine.views.Question_Answer', MagicMock()):
                            response = self.client.post(reverse('departsearch'), {
                                'textd': '内科'
                            })
                            
                            self.assertEqual(response.status_code, 200)
                            self.assertTemplateUsed(response, 'medicine/departsearch.html')
                            self.assertEqual(response.context['sign'], 1)
                            self.assertIn('info', response.context)
                            self.assertIn('depart', response.context)

    def test_departsearch_view_post_with_search_text(self):
        """测试departsearch视图 - 搜索特定疾病"""
        mock_graph = MagicMock()
        mock_graph.run.return_value.data.return_value = [
            {'n': {'name': '感冒', 'altername': '伤风', 'inspect': '血常规', 
                   'introduction': '常见疾病', 'population': '所有人', 'treatment': '休息'}}
        ]
        
        mock_node_matcher = MagicMock()
        mock_node_matcher.match.return_value = [{'name': '内科'}, {'name': '呼吸科'}]
        
        with patch('medicine.views.Graph', return_value=mock_graph):
            with patch('medicine.views.NodeMatcher', return_value=mock_node_matcher):
                with patch('medicine.views.Question_Match', MagicMock()):
                    with patch('medicine.views.Question_to_Cypher', MagicMock()):
                        with patch('medicine.views.Question_Answer', MagicMock()):
                            response = self.client.post(reverse('departsearch'), {
                                'textd': '内科',
                                'dd': '感冒'
                            })
                            
                            self.assertEqual(response.status_code, 200)
                            self.assertIn('info', response.context)

    def test_departsearch_view_post_no_results(self):
        """测试departsearch视图 - 没有搜索结果"""
        mock_graph = MagicMock()
        mock_graph.run.return_value.data.return_value = []
        
        mock_node_matcher = MagicMock()
        mock_node_matcher.match.return_value = [{'name': '内科'}]
        
        with patch('medicine.views.Graph', return_value=mock_graph):
            with patch('medicine.views.NodeMatcher', return_value=mock_node_matcher):
                with patch('medicine.views.Question_Match', MagicMock()):
                    with patch('medicine.views.Question_to_Cypher', MagicMock()):
                        with patch('medicine.views.Question_Answer', MagicMock()):
                            response = self.client.post(reverse('departsearch'), {
                                'textd': '内科'
                            })
                            
                            self.assertEqual(response.status_code, 200)
                            self.assertEqual(response.context['sign'], 1)


class TestViewIntegration(TestCase):
    """测试视图的集成功能"""

    def setUp(self):
        """设置测试环境"""
        self.client = Client()

    def test_complete_question_answering_flow(self):
        """测试完整的问答流程"""
        mock_match = MagicMock()
        mock_match.match.return_value = (
            {'word_dict': {'感冒': 'disease'}, 'question_types': ['disease_intro', 'disease_symptom']},
            ''
        )
        
        mock_cypher = MagicMock()
        mock_cypher.transfer.return_value = [
            {'question_type': 'disease_intro', 'match': ['MATCH (n:Disease) where n.name = "感冒" return n.name, n.introduction']},
            {'question_type': 'disease_symptom', 'match': ['MATCH (n:Disease)-[r:HAS_SYMPTOM]-(m:Symptom) where n.name = "感冒" return n.name, m.name']}
        ]
        
        mock_answer = MagicMock()
        mock_answer.match_answer.return_value = [
            '感冒的简介如下：这是一种常见的呼吸道疾病。',
            '感冒的症状有：咳嗽；发烧；头痛。'
        ]
        
        with patch('medicine.views.Graph', MagicMock()):
            with patch('medicine.views.Question_Match', return_value=mock_match):
                with patch('medicine.views.Question_to_Cypher', return_value=mock_cypher):
                    with patch('medicine.views.Question_Answer', return_value=mock_answer):
                        response = self.client.post(reverse('search'), {
                            'ybtn': '提交',
                            'searchtext': '感冒是什么病？有什么症状？'
                        })
                        
                        self.assertEqual(response.status_code, 200)
                        
                        mock_match.match.assert_called_once_with('感冒是什么病？有什么症状？')
                        mock_cypher.transfer.assert_called_once()
                        mock_answer.match_answer.assert_called_once()

    def test_department_search_with_multiple_results(self):
        """测试科室搜索 - 多个结果"""
        mock_graph = MagicMock()
        mock_graph.run.return_value.data.return_value = [
            {'n': {'name': '感冒', 'altername': '伤风', 'inspect': '血常规', 
                   'introduction': '常见疾病', 'population': '所有人', 'treatment': '休息'}},
            {'n': {'name': '流感', 'altername': '流行性感冒', 'inspect': '病毒检测', 
                   'introduction': '病毒性疾病', 'population': '所有人', 'treatment': '抗病毒治疗'}}
        ]
        
        mock_node_matcher = MagicMock()
        mock_node_matcher.match.return_value = [{'name': '内科'}, {'name': '呼吸科'}]
        
        with patch('medicine.views.Graph', return_value=mock_graph):
            with patch('medicine.views.NodeMatcher', return_value=mock_node_matcher):
                with patch('medicine.views.Question_Match', MagicMock()):
                    with patch('medicine.views.Question_to_Cypher', MagicMock()):
                        with patch('medicine.views.Question_Answer', MagicMock()):
                            response = self.client.post(reverse('departsearch'), {
                                'textd': '呼吸科'
                            })
                            
                            self.assertEqual(response.status_code, 200)
                            
                            info_list = list(response.context['info'])
                            self.assertEqual(len(info_list), 2)


class TestViewEdgeCases(TestCase):
    """测试视图的边界情况"""

    def setUp(self):
        """设置测试环境"""
        self.client = Client()

    def test_search_view_special_characters(self):
        """测试search视图 - 特殊字符"""
        mock_match = MagicMock()
        mock_match.match.return_value = ({}, '没有精准查询到您输入的内容')
        
        with patch('medicine.views.Graph', MagicMock()):
            with patch('medicine.views.Question_Match', return_value=mock_match):
                with patch('medicine.views.Question_to_Cypher', MagicMock()):
                    with patch('medicine.views.Question_Answer', MagicMock()):
                        response = self.client.post(reverse('search'), {
                            'ybtn': '提交',
                            'searchtext': '!@#$%^&*()'
                        })
                        
                        self.assertEqual(response.status_code, 200)

    def test_search_view_long_question(self):
        """测试search视图 - 长问题"""
        long_question = '感冒' * 100
        
        mock_match = MagicMock()
        mock_match.match.return_value = (
            {'word_dict': {'感冒': 'disease'}, 'question_types': ['disease_intro']},
            ''
        )
        
        with patch('medicine.views.Graph', MagicMock()):
            with patch('medicine.views.Question_Match', return_value=mock_match):
                with patch('medicine.views.Question_to_Cypher', MagicMock()):
                    with patch('medicine.views.Question_Answer', MagicMock()):
                        response = self.client.post(reverse('search'), {
                            'ybtn': '提交',
                            'searchtext': long_question
                        })
                        
                        self.assertEqual(response.status_code, 200)

    def test_departsearch_view_empty_department(self):
        """测试departsearch视图 - 空科室"""
        mock_graph = MagicMock()
        mock_node_matcher = MagicMock()
        mock_node_matcher.match.return_value = []
        
        with patch('medicine.views.Graph', return_value=mock_graph):
            with patch('medicine.views.NodeMatcher', return_value=mock_node_matcher):
                with patch('medicine.views.Question_Match', MagicMock()):
                    with patch('medicine.views.Question_to_Cypher', MagicMock()):
                        with patch('medicine.views.Question_Answer', MagicMock()):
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
