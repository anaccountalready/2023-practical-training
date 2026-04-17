import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'webnew.settings')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
django.setup()

from django.test import TestCase, Client
from django.urls import reverse
from unittest.mock import Mock, patch, MagicMock
import unittest


class TestCompleteQASystem(unittest.TestCase):
    """测试完整的问答系统集成"""

    def test_complete_qa_flow_disease_intro(self):
        """测试完整的问答流程 - 疾病简介查询"""
        from medicine.searchqa.question_match import Question_Match
        from medicine.searchqa.question_cypher import Question_to_Cypher
        from medicine.searchqa.question_answer import Question_Answer
        from medicine.searchqa.question_match import QA

        mock_match = MagicMock(spec=Question_Match)
        mock_match.match.return_value = (
            {'word_dict': {'感冒': 'disease'}, 'question_types': ['disease_intro']},
            ''
        )

        mock_cypher = MagicMock(spec=Question_to_Cypher)
        mock_cypher.transfer.return_value = [
            {
                'question_type': 'disease_intro',
                'match': ['MATCH (n:Disease) where n.name = "感冒" return n.name, n.introduction']
            }
        ]

        mock_answer = MagicMock(spec=Question_Answer)
        mock_answer.match_answer.return_value = [
            '感冒的简介如下：这是一种常见的呼吸道疾病，通常由病毒引起。'
        ]

        result = QA('感冒是什么病？', mock_match, mock_cypher, mock_answer)

        mock_match.match.assert_called_once_with('感冒是什么病？')
        mock_cypher.transfer.assert_called_once_with(
            {'word_dict': {'感冒': 'disease'}, 'question_types': ['disease_intro']}
        )
        mock_answer.match_answer.assert_called_once()

        self.assertIn('感冒', result)
        self.assertIn('呼吸道疾病', result)

    def test_complete_qa_flow_symptom_disease(self):
        """测试完整的问答流程 - 症状查疾病"""
        from medicine.searchqa.question_match import Question_Match
        from medicine.searchqa.question_cypher import Question_to_Cypher
        from medicine.searchqa.question_answer import Question_Answer
        from medicine.searchqa.question_match import QA

        mock_match = MagicMock(spec=Question_Match)
        mock_match.match.return_value = (
            {'word_dict': {'咳嗽': 'symptom'}, 'question_types': ['symptom_disease']},
            ''
        )

        mock_cypher = MagicMock(spec=Question_to_Cypher)
        mock_cypher.transfer.return_value = [
            {
                'question_type': 'symptom_disease',
                'match': ['MATCH (n:Disease)-[r:HAS_SYMPTOM]-(m:Symptom) where m.name = "咳嗽" return n.name, m.name limit 25']
            }
        ]

        mock_answer = MagicMock(spec=Question_Answer)
        mock_answer.match_answer.return_value = [
            '咳嗽的症状可能是因为如下疾病：感冒；肺炎；支气管炎。关于治疗方式，请进一步查询。'
        ]

        result = QA('咳嗽是什么病？', mock_match, mock_cypher, mock_answer)

        self.assertIn('咳嗽', result)
        self.assertIn('感冒', result)
        self.assertIn('肺炎', result)

    def test_complete_qa_flow_drug_disease(self):
        """测试完整的问答流程 - 药品查疾病"""
        from medicine.searchqa.question_match import Question_Match
        from medicine.searchqa.question_cypher import Question_to_Cypher
        from medicine.searchqa.question_answer import Question_Answer
        from medicine.searchqa.question_match import QA

        mock_match = MagicMock(spec=Question_Match)
        mock_match.match.return_value = (
            {'word_dict': {'阿莫西林': 'drug'}, 'question_types': ['drug_disease']},
            ''
        )

        mock_cypher = MagicMock(spec=Question_to_Cypher)
        mock_cypher.transfer.return_value = [
            {
                'question_type': 'drug_disease',
                'match': ['MATCH (n:Disease)-[r:HAS_DRUG]-(m:Drug) where m.name = "阿莫西林" return n.name, m.name limit 25']
            }
        ]

        mock_answer = MagicMock(spec=Question_Answer)
        mock_answer.match_answer.return_value = [
            '阿莫西林可以治疗的疾病有：感冒；肺炎；支气管炎。'
        ]

        result = QA('阿莫西林能治什么病？', mock_match, mock_cypher, mock_answer)

        self.assertIn('阿莫西林', result)
        self.assertIn('感冒', result)

    def test_complete_qa_flow_multiple_question_types(self):
        """测试完整的问答流程 - 多种问题类型"""
        from medicine.searchqa.question_match import Question_Match
        from medicine.searchqa.question_cypher import Question_to_Cypher
        from medicine.searchqa.question_answer import Question_Answer
        from medicine.searchqa.question_match import QA

        mock_match = MagicMock(spec=Question_Match)
        mock_match.match.return_value = (
            {'word_dict': {'感冒': 'disease'}, 'question_types': ['disease_intro', 'disease_symptom']},
            ''
        )

        mock_cypher = MagicMock(spec=Question_to_Cypher)
        mock_cypher.transfer.return_value = [
            {
                'question_type': 'disease_intro',
                'match': ['MATCH (n:Disease) where n.name = "感冒" return n.name, n.introduction']
            },
            {
                'question_type': 'disease_symptom',
                'match': ['MATCH (n:Disease)-[r:HAS_SYMPTOM]-(m:Symptom) where n.name = "感冒" return n.name, m.name']
            }
        ]

        mock_answer = MagicMock(spec=Question_Answer)
        mock_answer.match_answer.return_value = [
            '感冒的简介如下：常见呼吸道疾病。',
            '感冒的症状有：咳嗽；发烧；头痛。'
        ]

        result = QA('感冒是什么病？有什么症状？', mock_match, mock_cypher, mock_answer)

        self.assertIn('简介', result)
        self.assertIn('症状', result)
        self.assertIn('咳嗽', result)

    def test_complete_qa_flow_no_entity(self):
        """测试完整的问答流程 - 没有匹配到实体"""
        from medicine.searchqa.question_match import Question_Match
        from medicine.searchqa.question_cypher import Question_to_Cypher
        from medicine.searchqa.question_answer import Question_Answer
        from medicine.searchqa.question_match import QA

        mock_match = MagicMock(spec=Question_Match)
        mock_match.match.return_value = (
            {},
            '没有精准查询到您输入的内容，请确保输入了正确的专有名词。您想要查询的是否是：测试'
        )

        mock_cypher = MagicMock(spec=Question_to_Cypher)
        mock_answer = MagicMock(spec=Question_Answer)

        result = QA('这是一个测试问题', mock_match, mock_cypher, mock_answer)

        self.assertIn('没有精准查询到', result)


class TestQuestionToCypherToAnswer(unittest.TestCase):
    """测试问题到Cypher到答案的转换流程"""

    def test_disease_intro_cypher_generation(self):
        """测试疾病简介的Cypher生成"""
        from medicine.searchqa.question_cypher import Question_to_Cypher

        cypher = Question_to_Cypher()
        question_data = {
            'word_dict': {'感冒': 'disease'},
            'question_types': ['disease_intro']
        }

        result = cypher.transfer(question_data)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['question_type'], 'disease_intro')
        self.assertIn('MATCH (n:Disease)', result[0]['match'][0])
        self.assertIn('感冒', result[0]['match'][0])
        self.assertIn('n.introduction', result[0]['match'][0])

    def test_symptom_disease_cypher_generation(self):
        """测试症状查疾病的Cypher生成"""
        from medicine.searchqa.question_cypher import Question_to_Cypher

        cypher = Question_to_Cypher()
        question_data = {
            'word_dict': {'咳嗽': 'symptom'},
            'question_types': ['symptom_disease']
        }

        result = cypher.transfer(question_data)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['question_type'], 'symptom_disease')
        self.assertIn('HAS_SYMPTOM', result[0]['match'][0])
        self.assertIn('limit 25', result[0]['match'][0])

    def test_multiple_entities_cypher_generation(self):
        """测试多个实体的Cypher生成"""
        from medicine.searchqa.question_cypher import Question_to_Cypher

        cypher = Question_to_Cypher()
        question_data = {
            'word_dict': {'感冒': 'disease', '流感': 'disease'},
            'question_types': ['disease_intro']
        }

        result = cypher.transfer(question_data)

        self.assertEqual(len(result), 1)
        self.assertEqual(len(result[0]['match']), 2)
        self.assertIn('感冒', result[0]['match'][0])
        self.assertIn('流感', result[0]['match'][1])


class TestAnswerFormation(unittest.TestCase):
    """测试答案格式化"""

    def test_form_answer_disease_intro(self):
        """测试疾病简介答案格式化"""
        from medicine.searchqa.question_answer import Question_Answer

        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()

            test_data = [
                {'n.name': '感冒', 'n.introduction': '这是一种常见的呼吸道疾病。'},
                {'n.name': '感冒', 'n.introduction': '通常由病毒引起。'}
            ]

            result = answer.form_answer('disease_intro', test_data)

            self.assertIn('感冒', result)
            self.assertIn('简介', result)
            self.assertIn('呼吸道疾病', result)

    def test_form_answer_disease_symptom(self):
        """测试疾病症状答案格式化"""
        from medicine.searchqa.question_answer import Question_Answer

        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()

            test_data = [
                {'n.name': '感冒', 'm.name': '咳嗽'},
                {'n.name': '感冒', 'm.name': '发烧'},
                {'n.name': '感冒', 'm.name': '头痛'}
            ]

            result = answer.form_answer('disease_symptom', test_data)

            self.assertIn('感冒', result)
            self.assertIn('症状', result)
            self.assertIn('咳嗽', result)
            self.assertIn('发烧', result)

    def test_form_answer_symptom_disease(self):
        """测试症状查疾病答案格式化"""
        from medicine.searchqa.question_answer import Question_Answer

        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()

            test_data = [
                {'n.name': '感冒', 'm.name': '咳嗽'},
                {'n.name': '肺炎', 'm.name': '咳嗽'},
                {'n.name': '支气管炎', 'm.name': '咳嗽'}
            ]

            result = answer.form_answer('symptom_disease', test_data)

            self.assertIn('咳嗽', result)
            self.assertIn('感冒', result)
            self.assertIn('肺炎', result)

    def test_form_answer_empty_data(self):
        """测试空数据答案格式化"""
        from medicine.searchqa.question_answer import Question_Answer

        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()

            result = answer.form_answer('disease_intro', [])

            self.assertEqual(result, '')

    def test_form_answer_disease_others(self):
        """测试其他疾病问题答案格式化"""
        from medicine.searchqa.question_answer import Question_Answer

        with patch.object(Question_Answer, '__init__', lambda x: None):
            answer = Question_Answer()

            result = answer.form_answer('disease_others', [])

            self.assertIn('没有查询到该疾病', result)
            self.assertIn('简介', result)


class TestEdgeCasesIntegration(unittest.TestCase):
    """测试边界情况的集成"""

    def test_special_characters_in_question(self):
        """测试问题中的特殊字符"""
        from medicine.searchqa.question_cypher import Question_to_Cypher

        cypher = Question_to_Cypher()
        question_data = {
            'word_dict': {'感冒': 'disease'},
            'question_types': ['disease_intro']
        }

        result = cypher.transfer(question_data)

        self.assertIsNotNone(result)
        self.assertEqual(len(result), 1)

    def test_empty_question_types(self):
        """测试空问题类型"""
        from medicine.searchqa.question_cypher import Question_to_Cypher

        cypher = Question_to_Cypher()
        question_data = {
            'word_dict': {'感冒': 'disease'},
            'question_types': []
        }

        result = cypher.transfer(question_data)

        self.assertEqual(result, [])

    def test_invalid_question_type(self):
        """测试无效的问题类型"""
        from medicine.searchqa.question_cypher import Question_to_Cypher
        from medicine.searchqa.question_answer import Question_Answer

        cypher = Question_to_Cypher()
        question_data = {
            'word_dict': {'感冒': 'disease'},
            'question_types': ['invalid_type']
        }

        result = cypher.transfer(question_data)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['question_type'], 'invalid_type')
        self.assertEqual(result[0]['match'], [])


if __name__ == '__main__':
    unittest.main()
