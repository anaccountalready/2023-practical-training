import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from medicine.searchqa.question_cypher import Question_to_Cypher


class TestQuestionToCypher(unittest.TestCase):
    """测试Question_to_Cypher类的单元测试"""

    def setUp(self):
        """设置测试环境"""
        self.cypher = Question_to_Cypher()

    def test_transfer_empty_data(self):
        """测试transfer方法 - 空数据"""
        result = self.cypher.transfer({})
        self.assertEqual(result, [])

    def test_transfer_none_data(self):
        """测试transfer方法 - None数据"""
        result = self.cypher.transfer(None)
        self.assertEqual(result, [])

    def test_transfer_disease_intro(self):
        """测试transfer方法 - 疾病简介查询"""
        question_data = {
            'word_dict': {'感冒': 'disease'},
            'question_types': ['disease_intro']
        }
        
        result = self.cypher.transfer(question_data)
        
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['question_type'], 'disease_intro')
        self.assertIn('MATCH (n:Disease)', result[0]['match'][0])
        self.assertIn('感冒', result[0]['match'][0])
        self.assertIn('n.introduction', result[0]['match'][0])

    def test_transfer_disease_dept(self):
        """测试transfer方法 - 疾病科室查询"""
        question_data = {
            'word_dict': {'感冒': 'disease'},
            'question_types': ['disease_dept']
        }
        
        result = self.cypher.transfer(question_data)
        
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['question_type'], 'disease_dept')
        self.assertIn('DEPARTMENT_IS', result[0]['match'][0])
        self.assertIn('Department', result[0]['match'][0])

    def test_transfer_disease_symptom(self):
        """测试transfer方法 - 疾病症状查询"""
        question_data = {
            'word_dict': {'感冒': 'disease'},
            'question_types': ['disease_symptom']
        }
        
        result = self.cypher.transfer(question_data)
        
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['question_type'], 'disease_symptom')
        self.assertIn('HAS_SYMPTOM', result[0]['match'][0])
        self.assertIn('Symptom', result[0]['match'][0])

    def test_transfer_disease_check(self):
        """测试transfer方法 - 疾病检查项目查询"""
        question_data = {
            'word_dict': {'感冒': 'disease'},
            'question_types': ['disease_check']
        }
        
        result = self.cypher.transfer(question_data)
        
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['question_type'], 'disease_check')
        self.assertIn('n.inspect', result[0]['match'][0])

    def test_transfer_disease_drug(self):
        """测试transfer方法 - 疾病药物查询"""
        question_data = {
            'word_dict': {'感冒': 'disease'},
            'question_types': ['disease_drug']
        }
        
        result = self.cypher.transfer(question_data)
        
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['question_type'], 'disease_drug')
        self.assertIn('HAS_DRUG', result[0]['match'][0])
        self.assertIn('Drug', result[0]['match'][0])

    def test_transfer_disease_treat(self):
        """测试transfer方法 - 疾病治疗方法查询"""
        question_data = {
            'word_dict': {'感冒': 'disease'},
            'question_types': ['disease_treat']
        }
        
        result = self.cypher.transfer(question_data)
        
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['question_type'], 'disease_treat')
        self.assertIn('n.treatment', result[0]['match'][0])

    def test_transfer_disease_complication(self):
        """测试transfer方法 - 疾病并发症查询"""
        question_data = {
            'word_dict': {'感冒': 'disease'},
            'question_types': ['disease_complication']
        }
        
        result = self.cypher.transfer(question_data)
        
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['question_type'], 'disease_complication')
        self.assertIn('HAS_COMPLICATION', result[0]['match'][0])
        self.assertEqual(len(result[0]['match']), 2)

    def test_transfer_symptom_disease(self):
        """测试transfer方法 - 症状查疾病"""
        question_data = {
            'word_dict': {'头痛': 'symptom'},
            'question_types': ['symptom_disease']
        }
        
        result = self.cypher.transfer(question_data)
        
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['question_type'], 'symptom_disease')
        self.assertIn('HAS_SYMPTOM', result[0]['match'][0])
        self.assertIn('limit 25', result[0]['match'][0])

    def test_transfer_drug_disease(self):
        """测试transfer方法 - 药品查疾病"""
        question_data = {
            'word_dict': {'阿莫西林': 'drug'},
            'question_types': ['drug_disease']
        }
        
        result = self.cypher.transfer(question_data)
        
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['question_type'], 'drug_disease')
        self.assertIn('HAS_DRUG', result[0]['match'][0])
        self.assertIn('limit 25', result[0]['match'][0])

    def test_transfer_multiple_question_types(self):
        """测试transfer方法 - 多种问题类型"""
        question_data = {
            'word_dict': {'感冒': 'disease'},
            'question_types': ['disease_intro', 'disease_symptom']
        }
        
        result = self.cypher.transfer(question_data)
        
        self.assertEqual(len(result), 2)
        question_types = [r['question_type'] for r in result]
        self.assertIn('disease_intro', question_types)
        self.assertIn('disease_symptom', question_types)

    def test_transfer_multiple_entities(self):
        """测试transfer方法 - 多个实体"""
        question_data = {
            'word_dict': {'感冒': 'disease', '发烧': 'disease'},
            'question_types': ['disease_intro']
        }
        
        result = self.cypher.transfer(question_data)
        
        self.assertEqual(len(result), 1)
        self.assertEqual(len(result[0]['match']), 2)
        self.assertIn('感冒', result[0]['match'][0])
        self.assertIn('发烧', result[0]['match'][1])

    def test_transfer_no_match_entity(self):
        """测试transfer方法 - 没有匹配到实体"""
        question_data = {
            'word_dict': {},
            'question_types': ['no match entity']
        }
        
        result = self.cypher.transfer(question_data)
        
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['question_type'], 'no match entity')
        self.assertEqual(result[0]['match'], ['no match cypher'])

    def test_transfer_disease_others(self):
        """测试transfer方法 - 其他疾病问题"""
        question_data = {
            'word_dict': {'感冒': 'disease'},
            'question_types': ['disease_others']
        }
        
        result = self.cypher.transfer(question_data)
        
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['question_type'], 'disease_others')
        self.assertEqual(result[0]['match'], ['no match cypher'])

    def test_transfer_symptom_others(self):
        """测试transfer方法 - 其他症状问题"""
        question_data = {
            'word_dict': {'头痛': 'symptom'},
            'question_types': ['symptom_others']
        }
        
        result = self.cypher.transfer(question_data)
        
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['question_type'], 'symptom_others')
        self.assertEqual(result[0]['match'], ['no match cypher'])

    def test_transfer_drug_others(self):
        """测试transfer方法 - 其他药物问题"""
        question_data = {
            'word_dict': {'阿莫西林': 'drug'},
            'question_types': ['drug_others']
        }
        
        result = self.cypher.transfer(question_data)
        
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['question_type'], 'drug_others')
        self.assertEqual(result[0]['match'], ['no match cypher'])

    def test_match_cypher_empty_entity_list(self):
        """测试match_cypher方法 - 空实体列表"""
        result = self.cypher.match_cypher([], 'disease_intro')
        self.assertEqual(result, [])

    def test_match_cypher_none_entity_list(self):
        """测试match_cypher方法 - None实体列表"""
        result = self.cypher.match_cypher(None, 'disease_intro')
        self.assertEqual(result, [])


if __name__ == '__main__':
    unittest.main()
