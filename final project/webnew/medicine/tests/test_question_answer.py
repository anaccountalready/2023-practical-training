import unittest
from unittest.mock import Mock, patch, MagicMock
import sys
import os

mock_py2neo = MagicMock()
mock_py2neo.Graph = MagicMock()
mock_py2neo.NodeMatcher = MagicMock()
sys.modules['py2neo'] = mock_py2neo
sys.modules['py2neo.Graph'] = mock_py2neo.Graph
sys.modules['py2neo.NodeMatcher'] = mock_py2neo.NodeMatcher

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


class TestQuestionAnswer(unittest.TestCase):
    """测试Question_Answer类的单元测试"""

    def test_match_answer_empty_cyphers(self):
        """测试match_answer方法 - 空查询"""
        from medicine.searchqa.question_answer import Question_Answer
        
        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()
            
            result = answer.match_answer([])
            
            self.assertIsInstance(result, str)
            self.assertIn('没有理解您输入的问题', result)

    def test_match_answer_no_match_cypher(self):
        """测试match_answer方法 - 没有匹配的查询"""
        from medicine.searchqa.question_answer import Question_Answer
        
        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()
            answer.graph = MagicMock()
            
            cyphers = [{'question_type': 'no match entity', 'match': ['no match cypher']}]
            
            result = answer.match_answer(cyphers)
            
            self.assertEqual(len(result), 1)

    def test_form_answer_disease_intro(self):
        """测试form_answer方法 - 疾病简介"""
        from medicine.searchqa.question_answer import Question_Answer
        
        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()
            
            test_answer = [
                {'n.name': '感冒', 'n.introduction': '感冒是一种常见的呼吸道疾病。'},
                {'n.name': '感冒', 'n.introduction': '通常由病毒引起。'}
            ]
            
            result = answer.form_answer('disease_intro', test_answer)
            
            self.assertIn('感冒', result)
            self.assertIn('简介', result)

    def test_form_answer_disease_intro_no_data(self):
        """测试form_answer方法 - 疾病简介无数据"""
        from medicine.searchqa.question_answer import Question_Answer
        
        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()
            
            test_answer = [
                {'n.name': '未知疾病', 'n.introduction': None}
            ]
            
            result = answer.form_answer('disease_intro', test_answer)
            
            self.assertIn('没有查询到', result)
            self.assertIn('简介', result)

    def test_form_answer_disease_dept(self):
        """测试form_answer方法 - 疾病科室"""
        from medicine.searchqa.question_answer import Question_Answer
        
        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()
            
            test_answer = [
                {'n.name': '感冒', 'm.name': '内科'},
                {'n.name': '感冒', 'm.name': '呼吸科'}
            ]
            
            result = answer.form_answer('disease_dept', test_answer)
            
            self.assertIn('感冒', result)
            self.assertIn('科室', result)
            self.assertIn('内科', result)
            self.assertIn('呼吸科', result)

    def test_form_answer_disease_symptom(self):
        """测试form_answer方法 - 疾病症状"""
        from medicine.searchqa.question_answer import Question_Answer
        
        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()
            
            test_answer = [
                {'n.name': '感冒', 'm.name': '咳嗽'},
                {'n.name': '感冒', 'm.name': '发烧'},
                {'n.name': '感冒', 'm.name': '头痛'}
            ]
            
            result = answer.form_answer('disease_symptom', test_answer)
            
            self.assertIn('感冒', result)
            self.assertIn('症状', result)
            self.assertIn('咳嗽', result)
            self.assertIn('发烧', result)

    def test_form_answer_disease_check(self):
        """测试form_answer方法 - 疾病检查"""
        from medicine.searchqa.question_answer import Question_Answer
        
        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()
            
            test_answer = [
                {'n.name': '感冒', 'n.inspect': '血常规,胸片'}
            ]
            
            result = answer.form_answer('disease_check', test_answer)
            
            self.assertIn('感冒', result)
            self.assertIn('检查', result)
            self.assertIn('血常规', result)

    def test_form_answer_disease_drug(self):
        """测试form_answer方法 - 疾病药物"""
        from medicine.searchqa.question_answer import Question_Answer
        
        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()
            
            test_answer = [
                {'n.name': '感冒', 'm.name': '阿莫西林'},
                {'n.name': '感冒', 'm.name': '布洛芬'}
            ]
            
            result = answer.form_answer('disease_drug', test_answer)
            
            self.assertIn('感冒', result)
            self.assertIn('药物', result)
            self.assertIn('阿莫西林', result)
            self.assertIn('布洛芬', result)

    def test_form_answer_disease_treat(self):
        """测试form_answer方法 - 疾病治疗"""
        from medicine.searchqa.question_answer import Question_Answer
        
        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()
            
            test_answer = [
                {'n.name': '感冒', 'n.treatment': '休息,多喝水,药物治疗'}
            ]
            
            result = answer.form_answer('disease_treat', test_answer)
            
            self.assertIn('感冒', result)
            self.assertIn('治疗方法', result)
            self.assertIn('休息', result)

    def test_form_answer_disease_complication(self):
        """测试form_answer方法 - 疾病并发症"""
        from medicine.searchqa.question_answer import Question_Answer
        
        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()
            
            test_answer = [
                {'n.name': '感冒', 'm.name': '肺炎'},
                {'n.name': '感冒', 'm.name': '支气管炎'}
            ]
            
            result = answer.form_answer('disease_complication', test_answer)
            
            self.assertIn('感冒', result)
            self.assertIn('并发症', result)
            self.assertIn('肺炎', result)
            self.assertIn('支气管炎', result)

    def test_form_answer_symptom_disease(self):
        """测试form_answer方法 - 症状查疾病"""
        from medicine.searchqa.question_answer import Question_Answer
        
        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()
            
            test_answer = [
                {'n.name': '感冒', 'm.name': '咳嗽'},
                {'n.name': '肺炎', 'm.name': '咳嗽'},
                {'n.name': '支气管炎', 'm.name': '咳嗽'}
            ]
            
            result = answer.form_answer('symptom_disease', test_answer)
            
            self.assertIn('咳嗽', result)
            self.assertIn('感冒', result)
            self.assertIn('肺炎', result)

    def test_form_answer_drug_disease(self):
        """测试form_answer方法 - 药品查疾病"""
        from medicine.searchqa.question_answer import Question_Answer
        
        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()
            
            test_answer = [
                {'n.name': '感冒', 'm.name': '阿莫西林'},
                {'n.name': '肺炎', 'm.name': '阿莫西林'}
            ]
            
            result = answer.form_answer('drug_disease', test_answer)
            
            self.assertIn('阿莫西林', result)
            self.assertIn('感冒', result)
            self.assertIn('肺炎', result)

    def test_form_answer_disease_others(self):
        """测试form_answer方法 - 其他疾病问题"""
        from medicine.searchqa.question_answer import Question_Answer
        
        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()
            
            test_answer = []
            
            result = answer.form_answer('disease_others', test_answer)
            
            self.assertIn('没有查询到该疾病', result)
            self.assertIn('简介', result)
            self.assertIn('科室', result)

    def test_form_answer_symptom_others(self):
        """测试form_answer方法 - 其他症状问题"""
        from medicine.searchqa.question_answer import Question_Answer
        
        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()
            
            test_answer = []
            
            result = answer.form_answer('symptom_others', test_answer)
            
            self.assertIn('没有查询到该症状', result)
            self.assertIn('哪种疾病', result)

    def test_form_answer_drug_others(self):
        """测试form_answer方法 - 其他药物问题"""
        from medicine.searchqa.question_answer import Question_Answer
        
        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()
            
            test_answer = []
            
            result = answer.form_answer('drug_others', test_answer)
            
            self.assertIn('没有查询到该药物', result)
            self.assertIn('哪些疾病', result)

    def test_form_answer_empty_answer(self):
        """测试form_answer方法 - 空答案"""
        from medicine.searchqa.question_answer import Question_Answer
        
        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()
            
            result = answer.form_answer('disease_intro', [])
            
            self.assertEqual(result, '')

    def test_form_answer_disease_cause(self):
        """测试form_answer方法 - 疾病病因（注意：原代码中病因查询被注释了）"""
        from medicine.searchqa.question_answer import Question_Answer
        
        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()
            
            test_answer = [
                {'n.name': '感冒', 'n.cause': '病毒感染'}
            ]
            
            result = answer.form_answer('disease_cause', test_answer)
            
            self.assertIn('感冒', result)
            self.assertIn('病因', result)

    def test_match_answer_with_multiple_cyphers(self):
        """测试match_answer方法 - 多个查询"""
        from medicine.searchqa.question_answer import Question_Answer
        
        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()
            answer.graph = MagicMock()
            
            mock_results = [
                [{'n.name': '感冒', 'n.introduction': '常见呼吸道疾病'}],
                [{'n.name': '感冒', 'm.name': '咳嗽'}]
            ]
            
            answer.graph.run.return_value.data.side_effect = mock_results
            
            cyphers = [
                {'question_type': 'disease_intro', 'match': ['MATCH query 1']},
                {'question_type': 'disease_symptom', 'match': ['MATCH query 2']}
            ]
            
            result = answer.match_answer(cyphers)
            
            self.assertEqual(len(result), 2)


if __name__ == '__main__':
    unittest.main()
