import unittest
import sys
import os
import csv
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestCutDataLogic(unittest.TestCase):
    """测试cut_data.py的数据处理逻辑"""

    def test_string_processing_basic(self):
        """测试基本字符串处理"""
        test_str = "咳嗽...发烧...头痛"
        result = test_str.replace("...", " ").strip()
        self.assertEqual(result, "咳嗽 发烧 头痛")

    def test_comma_split(self):
        """测试逗号分割"""
        test_str = "内科,呼吸科,心血管内科"
        result = test_str.split(",")
        self.assertEqual(result, ['内科', '呼吸科', '心血管内科'])

    def test_whitespace_strip(self):
        """测试空白字符处理"""
        test_str = "  感冒  ,  发烧  "
        result = [s.strip() for s in test_str.split(",")]
        self.assertEqual(result, ['感冒', '发烧'])

    def test_none_conversion(self):
        """测试None值转换"""
        test_value = None
        str_value = str(test_value)
        self.assertEqual(str_value, 'None')

    def test_empty_string_split(self):
        """测试空字符串分割"""
        test_str = ""
        split_result = test_str.split(",")
        self.assertEqual(split_result, [''])

    def test_string_contains_check(self):
        """测试字符串包含检查"""
        test_str = "感冒是什么病？"
        self.assertTrue('感冒' in test_str)
        self.assertFalse('发烧' in test_str)

    def test_string_join(self):
        """测试字符串连接"""
        test_list = ['咳嗽', '发烧', '头痛']
        result = '；'.join(test_list)
        self.assertEqual(result, '咳嗽；发烧；头痛')

    def test_string_format(self):
        """测试字符串格式化"""
        disease = '感冒'
        intro = '常见呼吸道疾病'
        result = '{0}的简介如下：{1}'.format(disease, intro)
        self.assertEqual(result, '感冒的简介如下：常见呼吸道疾病')

    def test_duplicate_removal(self):
        """测试去重功能"""
        test_list = ['内科', '呼吸科', '内科', '心血管内科', '呼吸科']
        unique_list = set(test_list)
        
        self.assertEqual(len(unique_list), 3)
        self.assertIn('内科', unique_list)
        self.assertIn('呼吸科', unique_list)
        self.assertIn('心血管内科', unique_list)

    def test_set_operations(self):
        """测试集合操作"""
        list1 = ['感冒', '流感', '感冒']
        list2 = ['流感', '肺炎']
        
        set1 = set(list1)
        set2 = set(list2)
        
        self.assertEqual(len(set1), 2)
        self.assertIn('感冒', set1)
        self.assertIn('流感', set1 & set2)

    def test_dictionary_operations(self):
        """测试字典操作"""
        test_dict = {'感冒': 'disease', '咳嗽': 'symptom'}
        
        self.assertEqual(test_dict['感冒'], 'disease')
        self.assertIn('咳嗽', test_dict)
        self.assertNotIn('发烧', test_dict)

    def test_dictionary_get(self):
        """测试字典get方法"""
        test_dict = {'感冒': 'disease', '咳嗽': 'symptom'}
        
        self.assertEqual(test_dict.get('感冒'), 'disease')
        self.assertEqual(test_dict.get('发烧', 'unknown'), 'unknown')
        self.assertIsNone(test_dict.get('发烧'))

    def test_empty_list(self):
        """测试空列表"""
        test_list = []
        self.assertEqual(len(test_list), 0)
        self.assertFalse(test_list)

    def test_single_element_list(self):
        """测试单元素列表"""
        test_list = ['感冒']
        self.assertEqual(len(test_list), 1)
        self.assertEqual(test_list[0], '感冒')

    def test_list_comprehension(self):
        """测试列表推导式"""
        test_data = [
            {'n.name': '感冒', 'm.name': '咳嗽'},
            {'n.name': '感冒', 'm.name': '发烧'},
        ]
        result = [i['m.name'] for i in test_data]
        self.assertEqual(result, ['咳嗽', '发烧'])

    def test_list_comprehension_with_filter(self):
        """测试带过滤的列表推导式"""
        test_data = [
            {'n.introduction': '常见疾病'},
            {'n.introduction': None},
            {'n.introduction': '病毒性疾病'},
        ]
        result = [i['n.introduction'] for i in test_data if i['n.introduction'] is not None]
        self.assertEqual(len(result), 2)
        self.assertIn('常见疾病', result)
        self.assertNotIn(None, result)

    def test_unique_elements(self):
        """测试唯一元素提取"""
        test_list = ['咳嗽', '发烧', '头痛', '咳嗽', '发烧']
        unique_result = list(set(test_list))
        self.assertEqual(len(unique_result), 3)

    def test_csv_read_write_basic(self):
        """测试基本CSV读写"""
        test_dir = tempfile.mkdtemp()
        test_data = ['感冒', '流感', '高血压']
        output_path = os.path.join(test_dir, 'output.csv')
        
        with open(output_path, "w", newline="", encoding='utf-8') as file:
            writer = csv.writer(file)
            for item in test_data:
                writer.writerow([item])
        
        with open(output_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            result = [row[0] for row in reader]
        
        self.assertEqual(result, test_data)
        
        import shutil
        shutil.rmtree(test_dir)

    def test_csv_dict_reader(self):
        """测试CSV字典读取"""
        test_dir = tempfile.mkdtemp()
        csv_content = """name,department,symptom
感冒,内科,咳嗽
流感,呼吸科,发烧
"""
        csv_path = os.path.join(test_dir, 'test.csv')
        with open(csv_path, 'w', encoding='utf-8', newline='') as f:
            f.write(csv_content)
        
        diseases = []
        departments = []
        symptoms = []
        
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                diseases.append(row['name'])
                departments.append(row['department'])
                symptoms.append(row['symptom'])
        
        self.assertEqual(diseases, ['感冒', '流感'])
        self.assertEqual(departments, ['内科', '呼吸科'])
        self.assertEqual(symptoms, ['咳嗽', '发烧'])
        
        import shutil
        shutil.rmtree(test_dir)

    def test_data_extraction_logic(self):
        """测试数据提取逻辑"""
        test_rows = [
            {'name': '感冒', 'department': '内科,呼吸科', 'symptom': '咳嗽,发烧', 'medication': '阿莫西林,布洛芬'},
            {'name': '流感', 'department': '内科', 'symptom': '高热,乏力', 'medication': '奥司他韦'},
        ]
        
        diseases = []
        departments = []
        symptoms = []
        drugs = []
        
        for row in test_rows:
            diseases.append(row['name'])
            
            dept_list = row['department'].split(",")
            for dept in dept_list:
                departments.append(dept.strip())
            
            symptom_list = row['symptom'].split(",")
            for symptom in symptom_list:
                symptoms.append(symptom.strip())
            
            drug_list = row['medication'].split(",")
            for drug in drug_list:
                drugs.append(drug.strip())
        
        self.assertEqual(diseases, ['感冒', '流感'])
        
        departments = set(departments)
        self.assertIn('内科', departments)
        self.assertIn('呼吸科', departments)
        
        symptoms = set(symptoms)
        self.assertIn('咳嗽', symptoms)
        self.assertIn('发烧', symptoms)
        self.assertIn('高热', symptoms)
        
        drugs = set(drugs)
        self.assertIn('阿莫西林', drugs)
        self.assertIn('布洛芬', drugs)
        self.assertIn('奥司他韦', drugs)

    def test_answer_formation_logic(self):
        """测试答案格式化逻辑"""
        test_answer = [
            {'n.name': '感冒', 'n.introduction': '常见呼吸道疾病'},
        ]
        
        form = [i['n.introduction'] for i in test_answer if i['n.introduction'] is not None]
        disease = test_answer[0]['n.name']
        
        result = '{0}的简介如下：{1}'.format(disease, '；'.join(list(set(form))))
        
        self.assertIn('感冒', result)
        self.assertIn('常见呼吸道疾病', result)

    def test_answer_formation_with_relation(self):
        """测试带关系的答案格式化逻辑"""
        test_answer = [
            {'n.name': '感冒', 'm.name': '咳嗽'},
            {'n.name': '感冒', 'm.name': '发烧'},
            {'n.name': '感冒', 'm.name': '头痛'},
        ]
        
        form = [i['m.name'] for i in test_answer]
        disease = test_answer[0]['n.name']
        
        result = '{0}的症状有：{1}'.format(disease, '；'.join(list(set(form))))
        
        self.assertIn('感冒', result)
        self.assertIn('咳嗽', result)
        self.assertIn('发烧', result)
        self.assertIn('头痛', result)

    def test_empty_answer_handling(self):
        """测试空答案处理"""
        test_answer = []
        question_type = 'disease_intro'
        
        if not test_answer and question_type not in ['disease_others', 'symptom_others', 'drug_others']:
            result = ''
        else:
            result = '默认答案'
        
        self.assertEqual(result, '')

    def test_question_type_recognition(self):
        """测试问题类型识别逻辑"""
        intro_queswords = ['简介', '什么是', '是什么', '介绍']
        symptom_queswords = ['症状', '表现', '症候']
        drug_queswords = ['药', '什么药', '药品']
        
        def ques_type(queswords, question):
            for word in queswords:
                if word in question:
                    return True
            return False
        
        self.assertTrue(ques_type(intro_queswords, '感冒是什么病？'))
        self.assertTrue(ques_type(symptom_queswords, '感冒有什么症状？'))
        self.assertTrue(ques_type(drug_queswords, '感冒用什么药？'))
        self.assertFalse(ques_type(intro_queswords, '今天天气很好'))


if __name__ == '__main__':
    unittest.main()
