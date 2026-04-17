import unittest
from unittest.mock import Mock, patch, MagicMock
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


class TestQuestionMatch(unittest.TestCase):
    """测试Question_Match类的单元测试"""

    def setUp(self):
        """设置测试环境"""
        self.mock_ahocorasick = MagicMock()
        self.mock_jieba = MagicMock()
        self.mock_sentence_transformers = MagicMock()
        
        self.patcher1 = patch('ahocorasick.Automaton', self.mock_ahocorasick)
        self.patcher2 = patch('jieba.load_userdict', MagicMock())
        self.patcher3 = patch('jieba.posseg.cut', MagicMock())
        
        self.patcher1.start()
        self.patcher2.start()
        self.patcher3.start()

    def tearDown(self):
        """清理测试环境"""
        self.patcher1.stop()
        self.patcher2.stop()
        self.patcher3.stop()

    def test_ques_type_with_matching_word(self):
        """测试ques_type方法 - 存在匹配的疑问词"""
        from medicine.searchqa.question_match import Question_Match
        
        with patch.object(Question_Match, '__init__', lambda x: None):
            matcher = Question_Match()
            matcher.intro_queswords = ['简介', '什么是', '是什么']
            
            result = matcher.ques_type(matcher.intro_queswords, '感冒是什么病？')
            self.assertTrue(result)

    def test_ques_type_without_matching_word(self):
        """测试ques_type方法 - 不存在匹配的疑问词"""
        from medicine.searchqa.question_match import Question_Match
        
        with patch.object(Question_Match, '__init__', lambda x: None):
            matcher = Question_Match()
            matcher.intro_queswords = ['简介', '什么是', '是什么']
            
            result = matcher.ques_type(matcher.intro_queswords, '今天天气很好')
            self.assertFalse(result)

    def test_ques_type_empty_question(self):
        """测试ques_type方法 - 空问题"""
        from medicine.searchqa.question_match import Question_Match
        
        with patch.object(Question_Match, '__init__', lambda x: None):
            matcher = Question_Match()
            matcher.intro_queswords = ['简介', '什么是', '是什么']
            
            result = matcher.ques_type(matcher.intro_queswords, '')
            self.assertFalse(result)

    def test_extract_words_basic(self):
        """测试extract_words方法 - 基本功能"""
        from medicine.searchqa.question_match import Question_Match
        
        with patch.object(Question_Match, '__init__', lambda x: None):
            matcher = Question_Match()
            matcher.wordlist = ['感冒', '发烧', '头痛']
            matcher.worddict = {'感冒': 'disease', '发烧': 'symptom', '头痛': 'symptom'}
            
            mock_actree = MagicMock()
            mock_actree.iter.return_value = [(0, (0, '感冒')), (1, (1, '发烧'))]
            matcher.actree = mock_actree
            
            result = matcher.extract_words('我感冒了还有点发烧')
            
            self.assertIn('感冒', result)
            self.assertIn('发烧', result)
            self.assertEqual(result['感冒'], 'disease')
            self.assertEqual(result['发烧'], 'symptom')

    def test_extract_words_with_substring(self):
        """测试extract_words方法 - 处理包含关系的词"""
        from medicine.searchqa.question_match import Question_Match
        
        with patch.object(Question_Match, '__init__', lambda x: None):
            matcher = Question_Match()
            matcher.wordlist = ['感冒', '流行性感冒', '发烧']
            matcher.worddict = {'感冒': 'disease', '流行性感冒': 'disease', '发烧': 'symptom'}
            
            mock_actree = MagicMock()
            mock_actree.iter.return_value = [(0, (0, '感冒')), (1, (1, '流行性感冒'))]
            matcher.actree = mock_actree
            
            result = matcher.extract_words('我得了流行性感冒')
            
            self.assertIn('流行性感冒', result)
            self.assertNotIn('感冒', result)

    def test_extract_words_empty_question(self):
        """测试extract_words方法 - 空问题"""
        from medicine.searchqa.question_match import Question_Match
        
        with patch.object(Question_Match, '__init__', lambda x: None):
            matcher = Question_Match()
            matcher.wordlist = []
            matcher.worddict = {}
            
            mock_actree = MagicMock()
            mock_actree.iter.return_value = []
            matcher.actree = mock_actree
            
            result = matcher.extract_words('')
            
            self.assertEqual(result, {})

    def test_match_disease_intro_question(self):
        """测试match方法 - 疾病简介问题"""
        from medicine.searchqa.question_match import Question_Match
        
        with patch.object(Question_Match, '__init__', lambda x: None):
            matcher = Question_Match()
            matcher.intro_queswords = ['简介', '什么是', '是什么']
            matcher.dept_queswords = ['属于', '什么科']
            matcher.cause_queswords = ['为什么', '原因']
            matcher.symptom_queswords = ['症状', '表现']
            matcher.check_queswords = ['检查', '项目']
            matcher.drug_queswords = ['药', '什么药']
            matcher.treat_queswords = ['怎么治', '方法']
            matcher.cmp_queswords = ['并发症', '并发']
            matcher.disease_queswords = ['怎么办', '什么病']
            matcher.cure_queswords = ['治什么', '治疗什么']
            matcher.all_disease_queswords = matcher.intro_queswords + matcher.dept_queswords + \
                matcher.cause_queswords + matcher.symptom_queswords + matcher.check_queswords + \
                matcher.drug_queswords + matcher.treat_queswords + matcher.cmp_queswords
            
            matcher.wordlist = ['感冒']
            matcher.worddict = {'感冒': 'disease'}
            
            mock_extract_words = MagicMock(return_value={'感冒': 'disease'})
            matcher.extract_words = mock_extract_words
            
            result, no_entity = matcher.match('感冒是什么病？')
            
            self.assertIn('word_dict', result)
            self.assertIn('question_types', result)
            self.assertIn('disease_intro', result['question_types'])

    def test_match_symptom_disease_question(self):
        """测试match方法 - 症状查疾病问题"""
        from medicine.searchqa.question_match import Question_Match
        
        with patch.object(Question_Match, '__init__', lambda x: None):
            matcher = Question_Match()
            matcher.intro_queswords = ['简介', '什么是', '是什么']
            matcher.dept_queswords = ['属于', '什么科']
            matcher.cause_queswords = ['为什么', '原因']
            matcher.symptom_queswords = ['症状', '表现']
            matcher.check_queswords = ['检查', '项目']
            matcher.drug_queswords = ['药', '什么药']
            matcher.treat_queswords = ['怎么治', '方法']
            matcher.cmp_queswords = ['并发症', '并发']
            matcher.disease_queswords = ['怎么办', '什么病']
            matcher.cure_queswords = ['治什么', '治疗什么']
            matcher.all_disease_queswords = matcher.intro_queswords + matcher.dept_queswords + \
                matcher.cause_queswords + matcher.symptom_queswords + matcher.check_queswords + \
                matcher.drug_queswords + matcher.treat_queswords + matcher.cmp_queswords
            
            matcher.wordlist = ['头痛']
            matcher.worddict = {'头痛': 'symptom'}
            
            mock_extract_words = MagicMock(return_value={'头痛': 'symptom'})
            matcher.extract_words = mock_extract_words
            
            result, no_entity = matcher.match('头痛是什么病？')
            
            self.assertIn('question_types', result)
            self.assertIn('symptom_disease', result['question_types'])

    def test_match_drug_disease_question(self):
        """测试match方法 - 药品查疾病问题"""
        from medicine.searchqa.question_match import Question_Match
        
        with patch.object(Question_Match, '__init__', lambda x: None):
            matcher = Question_Match()
            matcher.intro_queswords = ['简介', '什么是', '是什么']
            matcher.dept_queswords = ['属于', '什么科']
            matcher.cause_queswords = ['为什么', '原因']
            matcher.symptom_queswords = ['症状', '表现']
            matcher.check_queswords = ['检查', '项目']
            matcher.drug_queswords = ['药', '什么药']
            matcher.treat_queswords = ['怎么治', '方法']
            matcher.cmp_queswords = ['并发症', '并发']
            matcher.disease_queswords = ['怎么办', '什么病']
            matcher.cure_queswords = ['治什么', '治疗什么']
            matcher.all_disease_queswords = matcher.intro_queswords + matcher.dept_queswords + \
                matcher.cause_queswords + matcher.symptom_queswords + matcher.check_queswords + \
                matcher.drug_queswords + matcher.treat_queswords + matcher.cmp_queswords
            
            matcher.wordlist = ['阿莫西林']
            matcher.worddict = {'阿莫西林': 'drug'}
            
            mock_extract_words = MagicMock(return_value={'阿莫西林': 'drug'})
            matcher.extract_words = mock_extract_words
            
            result, no_entity = matcher.match('阿莫西林能治什么病？')
            
            self.assertIn('question_types', result)
            self.assertIn('drug_disease', result['question_types'])

    def test_match_no_entity(self):
        """测试match方法 - 没有匹配到实体"""
        from medicine.searchqa.question_match import Question_Match
        
        with patch.object(Question_Match, '__init__', lambda x: None):
            matcher = Question_Match()
            matcher.intro_queswords = ['简介', '什么是', '是什么']
            matcher.dept_queswords = ['属于', '什么科']
            matcher.cause_queswords = ['为什么', '原因']
            matcher.symptom_queswords = ['症状', '表现']
            matcher.check_queswords = ['检查', '项目']
            matcher.drug_queswords = ['药', '什么药']
            matcher.treat_queswords = ['怎么治', '方法']
            matcher.cmp_queswords = ['并发症', '并发']
            matcher.disease_queswords = ['怎么办', '什么病']
            matcher.cure_queswords = ['治什么', '治疗什么']
            matcher.all_disease_queswords = matcher.intro_queswords + matcher.dept_queswords + \
                matcher.cause_queswords + matcher.symptom_queswords + matcher.check_queswords + \
                matcher.drug_queswords + matcher.treat_queswords + matcher.cmp_queswords
            
            matcher.wordlist = []
            matcher.worddict = {}
            matcher.model = MagicMock()
            matcher.wordlist_embeddings = []
            
            mock_extract_words = MagicMock(return_value={})
            matcher.extract_words = mock_extract_words
            
            mock_pseg = MagicMock()
            mock_pseg.cut.return_value = iter([('测试', 'n')])
            
            with patch('medicine.searchqa.question_match.pseg', mock_pseg):
                result, no_entity = matcher.match('这是一个不存在的实体')
            
            self.assertTrue('没有精准查询到' in no_entity or result == {})


class TestQAFunction(unittest.TestCase):
    """测试QA函数的单元测试"""

    def test_QA_basic_flow(self):
        """测试QA函数的基本流程"""
        from medicine.searchqa.question_match import QA
        
        mock_match = MagicMock()
        mock_match.match.return_value = ({'word_dict': {'感冒': 'disease'}, 'question_types': ['disease_intro']}, '')
        
        mock_cypher = MagicMock()
        mock_cypher.transfer.return_value = [{'question_type': 'disease_intro', 'match': ['MATCH (n:Disease) where n.name = "感冒" return n.name, n.introduction']}]
        
        mock_answer = MagicMock()
        mock_answer.match_answer.return_value = ['感冒是一种常见的呼吸道疾病。']
        
        result = QA('感冒是什么病？', mock_match, mock_cypher, mock_answer)
        
        mock_match.match.assert_called_once_with('感冒是什么病？')
        mock_cypher.transfer.assert_called_once()
        mock_answer.match_answer.assert_called_once()
        self.assertIn('感冒', result)

    def test_QA_with_no_entity(self):
        """测试QA函数 - 没有匹配到实体的情况"""
        from medicine.searchqa.question_match import QA
        
        mock_match = MagicMock()
        mock_match.match.return_value = ({}, '没有精准查询到您输入的内容。您想要查询的是否是：测试')
        
        mock_cypher = MagicMock()
        mock_answer = MagicMock()
        mock_answer.match_answer.return_value = []
        
        result = QA('这是一个测试问题', mock_match, mock_cypher, mock_answer)
        
        self.assertIn('没有精准查询到', result)


if __name__ == '__main__':
    unittest.main()
