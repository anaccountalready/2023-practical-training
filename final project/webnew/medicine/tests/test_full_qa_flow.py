import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from py2neo import Graph, NodeMatcher

NEO4J_URI = 'neo4j+s://32ae448c.databases.neo4j.io'
NEO4J_USERNAME = '32ae448c'
NEO4J_PASSWORD = '3twNGFRcDw3GaQNrGxK6QGNSYZB_i9QRGnUIAg_qeM0'


class QuestionToCypher:
    """复制自 question_cypher.py，用于测试"""
    
    def transfer(self, question_data):
        if not question_data:
            return []
        word_dict = question_data['word_dict']
        disease_list = []
        symptom_list = []
        drug_list = []
        for entity, type in word_dict.items():
            if type == 'disease':
                disease_list.append(entity)
            elif type == 'symptom':
                symptom_list.append(entity)
            elif type == 'drug':
                drug_list.append(entity)
        question_types = question_data['question_types']
        cyphers = []
        for question_type in question_types:
            cypher = {}
            match = []
            cypher['question_type'] = question_type
            if question_type == 'disease_intro' or question_type == 'disease_dept' \
                    or question_type == 'disease_cause' or question_type == 'disease_symptom' \
                    or question_type == 'disease_check' or question_type == 'disease_drug' \
                    or question_type == 'disease_treat' or question_type == 'disease_complication':
                match = self.match_cypher(disease_list, question_type)
            elif question_type == 'symptom_disease':
                match = self.match_cypher(symptom_list, question_type)
            elif question_type == 'drug_disease':
                match = self.match_cypher(drug_list, question_type)
            elif question_type == 'disease_others' or question_type == 'symptom_others' or question_type == 'drug_others' \
                    or question_type == 'no match entity':
                match = ["no match cypher"]
            if match:
                cypher['match'] = match
                cyphers.append(cypher)
        return cyphers

    def match_cypher(self, entity_list, question_type):
        if not entity_list:
            return []
        match = []
        if question_type == 'disease_intro':
            match = ["MATCH (n:Disease) where n.name = '{}' return n.name, n.introduction".format(i) for i in
                     entity_list]
        elif question_type == 'disease_dept':
            match = [
                "MATCH (n:Disease)-[r:DEPARTMENT_IS]-(m:Department) where n.name = '{}' return n.name, m.name".format(i)
                for i in entity_list]
        elif question_type == 'disease_symptom':
            match = ["MATCH (n:Disease)-[r:HAS_SYMPTOM]-(m:Symptom) where n.name = '{}' return n.name, m.name".format(i)
                     for i in entity_list]
        elif question_type == 'disease_check':
            match = ["MATCH (n:Disease) where n.name = '{}' return n.name, n.inspect".format(i) for i in entity_list]
        elif question_type == 'disease_drug':
            match = ["MATCH (n:Disease)-[r:HAS_DRUG]-(m:Drug) where n.name = '{}' return n.name, m.name".format(i) for i
                     in entity_list]
        elif question_type == 'disease_treat':
            match = ["MATCH (n:Disease) where n.name = '{}' return n.name, n.treatment".format(i) for i in entity_list]
        elif question_type == 'disease_complication':
            match_1 = [
                "MATCH (n:Disease)-[r:HAS_COMPLICATION]-(m:Disease) where n.name = '{}' return n.name, m.name".format(i)
                for i in entity_list]
            match_2 = [
                "MATCH (m:Disease)-[r:HAS_COMPLICATION]-(n:Disease) where n.name = '{}' return n.name, m.name".format(i)
                for i in entity_list]
            match = match_1 + match_2
        elif question_type == 'symptom_disease':
            match = [
                "MATCH (n:Disease)-[r:HAS_SYMPTOM]-(m:Symptom) where m.name = '{}' return n.name, m.name limit 25".format(
                    i) for i in entity_list]
        elif question_type == 'drug_disease':
            match = [
                "MATCH (n:Disease)-[r:HAS_DRUG]-(m:Drug) where m.name = '{}' return n.name, m.name limit 25".format(i)
                for i in entity_list]
        return match


class QuestionAnswer:
    """修改自 question_answer.py，使用配置的Neo4j连接"""
    
    def __init__(self, graph):
        self.graph = graph

    def match_answer(self, cyphers):
        output_answer = []
        if not cyphers:
            output_answer = '''没有理解您输入的问题。您可以询问疾病的介绍、症状、治疗方法、并发症，以及药物的用途等信息。以下是一些供参考的问法：
            - 最近总是咳嗽、打喷嚏，怎么办？
            - 小儿癫痫是什么病，怎么治？
            - 家里有一盒金莲花胶囊，这是干什么用的？'''
        for cypher in cyphers:
            question_type = cypher['question_type']
            match = cypher['match']
            answer = []
            for query in match:
                if query != "no match cypher":
                    cursors = self.graph.run(query).data()
                    answer += (cursors)
            output_answer.append(self.form_answer(question_type, answer))
        return output_answer

    def form_answer(self, question_type, answer):
        output_answer = []
        if not answer and question_type != 'disease_others' and question_type != 'symptom_others' and question_type != 'drug_others':
            return ''
        if question_type == 'disease_intro':
            form = [i['n.introduction'] for i in answer if i['n.introduction'] != None]
            disease = answer[0]['n.name']
            output_answer = '{0}的简介如下：{1}'.format(disease, '；'.join(
                list(set(form)))) if form != [] else '没有查询到{0}的简介，请尝试其他问题。'.format(disease)
        elif question_type == 'disease_dept':
            form = [i['m.name'] for i in answer]
            disease = answer[0]['n.name']
            output_answer = '{0}隶属的科室是：{1}'.format(disease, '；'.join(
                list(set(form)))) if form != [] else '没有查询到{0}隶属的科室，请尝试其他问题。'.format(disease)
        elif question_type == 'disease_symptom':
            form = [i['m.name'] for i in answer]
            disease = answer[0]['n.name']
            output_answer = '{0}的症状有：{1}'.format(disease, '；'.join(
                list(set(form)))) if form != [] else '没有查询到{0}的症状，请尝试其他问题。'.format(disease)
        elif question_type == 'disease_check':
            form = [i['n.inspect'] for i in answer if i['n.inspect'] != None]
            disease = answer[0]['n.name']
            output_answer = '检查{0}要做的项目有：{1}'.format(disease, '；'.join(
                list(set(form)))) if form != [] else '没有查询到{0}的相关检查项目，请尝试其他问题。'.format(disease)
        elif question_type == 'disease_drug':
            form = [i['m.name'] for i in answer]
            disease = answer[0]['n.name']
            output_answer = '治疗{0}的药物有：{1}'.format(disease, '；'.join(
                list(set(form)))) if form != [] else '没有查询到能治疗{0}的药物，请尝试其他问题。'.format(disease)
        elif question_type == 'disease_treat':
            form = [i['n.treatment'] for i in answer if i['n.treatment'] != None]
            disease = answer[0]['n.name']
            output_answer = '{0}的治疗方法有：{1}'.format(disease, '；'.join(
                list(set(form)))) if form != [] else '没有查询到{0}的治疗方法，请尝试其他问题。'.format(disease)
        elif question_type == 'disease_complication':
            form = [i['m.name'] for i in answer]
            disease = answer[0]['n.name']
            output_answer = '{0}的并发症有：{1}'.format(disease, '；'.join(
                list(set(form)))) if form != [] else '没有查询到{0}的并发症，请尝试其他问题。'.format(disease)
        elif question_type == 'symptom_disease':
            form = [i['n.name'] for i in answer]
            symptom = answer[0]['m.name']
            output_answer = '{0}的症状可能是因为如下疾病：{1}。关于治疗方式，请进一步查询。'.format(symptom, '；'.join(list(set(form)))) if form != [] else '没有查询到{0}可能对应的疾病，请尝试其他问题。'.format(symptom)
        elif question_type == 'drug_disease':
            form = [i['n.name'] for i in answer]
            drug = answer[0]['m.name']
            output_answer = '{0}可以治疗的疾病有：{1}'.format(drug, '；'.join(list(set(form)))) if form != [] else '没有查询到{0}可以治疗的疾病，请尝试其他问题。'.format(drug)
        elif question_type == 'disease_others':
            output_answer = '没有查询到该疾病的相关信息。您是否想问：疾病的简介/所属科室/病因/症状/检查项目/药物/治疗方法/并发症？'
        elif question_type == 'symptom_others':
            output_answer = '没有查询到该症状的相关信息。您是否想问：该症状可能属于哪种疾病？'
        elif question_type == 'drug_others':
            output_answer = '没有查询到该药物的相关信息。您是否想问：该药物可以治疗哪些疾病？'
        return output_answer


class TestFullQAFlow(unittest.TestCase):
    """完整的问答流程测试 - 显示详细的中间过程"""

    @classmethod
    def setUpClass(cls):
        """初始化Neo4j连接"""
        print("\n" + "="*80)
        print("初始化测试环境")
        print("="*80)
        print(f"连接Neo4j数据库: {NEO4J_URI}")
        
        cls.graph = Graph(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))
        cls.cypher_generator = QuestionToCypher()
        cls.answer_formatter = QuestionAnswer(cls.graph)
        
        result = cls.graph.run("MATCH (n) RETURN count(n) as count")
        count = result.evaluate()
        print(f"数据库节点数量: {count}")
        print("初始化完成!\n")

    def print_separator(self, title):
        """打印分隔线"""
        print("\n" + "="*80)
        print(f"【{title}】")
        print("="*80)

    def test_01_disease_intro_flow(self):
        """测试1: 疾病简介查询完整流程"""
        self.print_separator("测试1: 疾病简介查询")
        
        question = "感冒是什么病？"
        print(f"\n用户问题: {question}")
        
        print("\n[步骤1] 问题分析 - 提取实体和问题类型")
        print("-"*40)
        print("  模拟实体提取 (Question_Match.match):")
        print("    提取到的实体: {'感冒': 'disease'}")
        print("    识别的问题类型: ['disease_intro'] (关键词: '是什么')")
        
        question_data = {
            'word_dict': {'感冒': 'disease'},
            'question_types': ['disease_intro']
        }
        
        print("\n[步骤2] 生成Cypher查询 (Question_to_Cypher.transfer)")
        print("-"*40)
        cyphers = self.cypher_generator.transfer(question_data)
        print(f"  生成的Cypher:")
        for c in cyphers:
            print(f"    问题类型: {c['question_type']}")
            for m in c['match']:
                print(f"    Cypher: {m}")
        
        print("\n[步骤3] 执行数据库查询")
        print("-"*40)
        for cypher in cyphers:
            for query in cypher['match']:
                print(f"\n  执行查询: {query}")
                result = self.graph.run(query).data()
                print(f"  查询结果: {result}")
        
        print("\n[步骤4] 格式化答案 (Question_Answer.match_answer)")
        print("-"*40)
        answers = self.answer_formatter.match_answer(cyphers)
        print(f"\n  格式化后的答案:")
        for ans in answers:
            print(f"    {ans}")
        
        final_answer = "".join(answers)
        print(f"\n[最终回答]")
        print("-"*40)
        print(f"  {final_answer}")
        
        self.assertIn("感冒", final_answer)
        self.assertIn("呼吸道", final_answer)
        print("\n✅ 测试通过!")

    def test_02_disease_symptom_flow(self):
        """测试2: 疾病症状查询完整流程"""
        self.print_separator("测试2: 疾病症状查询")
        
        question = "感冒有什么症状？"
        print(f"\n用户问题: {question}")
        
        print("\n[步骤1] 问题分析")
        print("-"*40)
        print("  提取到的实体: {'感冒': 'disease'}")
        print("  识别的问题类型: ['disease_symptom'] (关键词: '症状')")
        
        question_data = {
            'word_dict': {'感冒': 'disease'},
            'question_types': ['disease_symptom']
        }
        
        print("\n[步骤2] 生成Cypher查询")
        print("-"*40)
        cyphers = self.cypher_generator.transfer(question_data)
        for c in cyphers:
            print(f"  问题类型: {c['question_type']}")
            for m in c['match']:
                print(f"  Cypher: {m}")
        
        print("\n[步骤3] 执行数据库查询")
        print("-"*40)
        for cypher in cyphers:
            for query in cypher['match']:
                print(f"\n  执行查询: {query}")
                result = self.graph.run(query).data()
                print(f"  查询结果: {result}")
        
        print("\n[步骤4] 格式化答案")
        print("-"*40)
        answers = self.answer_formatter.match_answer(cyphers)
        final_answer = "".join(answers)
        print(f"\n  格式化后的答案: {final_answer}")
        
        print(f"\n[最终回答]")
        print("-"*40)
        print(f"  {final_answer}")
        
        self.assertIn("感冒", final_answer)
        self.assertTrue(any(s in final_answer for s in ['咳嗽', '发烧', '头痛']))
        print("\n✅ 测试通过!")

    def test_03_symptom_to_disease_flow(self):
        """测试3: 症状查疾病完整流程"""
        self.print_separator("测试3: 症状查疾病")
        
        question = "咳嗽是什么病？"
        print(f"\n用户问题: {question}")
        
        print("\n[步骤1] 问题分析")
        print("-"*40)
        print("  提取到的实体: {'咳嗽': 'symptom'}")
        print("  识别的问题类型: ['symptom_disease'] (关键词: '什么病')")
        
        question_data = {
            'word_dict': {'咳嗽': 'symptom'},
            'question_types': ['symptom_disease']
        }
        
        print("\n[步骤2] 生成Cypher查询")
        print("-"*40)
        cyphers = self.cypher_generator.transfer(question_data)
        for c in cyphers:
            print(f"  问题类型: {c['question_type']}")
            for m in c['match']:
                print(f"  Cypher: {m}")
        
        print("\n[步骤3] 执行数据库查询")
        print("-"*40)
        for cypher in cyphers:
            for query in cypher['match']:
                print(f"\n  执行查询: {query}")
                result = self.graph.run(query).data()
                print(f"  查询结果: {result}")
        
        print("\n[步骤4] 格式化答案")
        print("-"*40)
        answers = self.answer_formatter.match_answer(cyphers)
        final_answer = "".join(answers)
        print(f"\n  格式化后的答案: {final_answer}")
        
        print(f"\n[最终回答]")
        print("-"*40)
        print(f"  {final_answer}")
        
        self.assertIn("咳嗽", final_answer)
        self.assertIn("感冒", final_answer)
        print("\n✅ 测试通过!")

    def test_04_drug_to_disease_flow(self):
        """测试4: 药品查疾病完整流程"""
        self.print_separator("测试4: 药品查疾病")
        
        question = "布洛芬能治什么病？"
        print(f"\n用户问题: {question}")
        
        print("\n[步骤1] 问题分析")
        print("-"*40)
        print("  提取到的实体: {'布洛芬': 'drug'}")
        print("  识别的问题类型: ['drug_disease'] (关键词: '治什么')")
        
        question_data = {
            'word_dict': {'布洛芬': 'drug'},
            'question_types': ['drug_disease']
        }
        
        print("\n[步骤2] 生成Cypher查询")
        print("-"*40)
        cyphers = self.cypher_generator.transfer(question_data)
        for c in cyphers:
            print(f"  问题类型: {c['question_type']}")
            for m in c['match']:
                print(f"  Cypher: {m}")
        
        print("\n[步骤3] 执行数据库查询")
        print("-"*40)
        for cypher in cyphers:
            for query in cypher['match']:
                print(f"\n  执行查询: {query}")
                result = self.graph.run(query).data()
                print(f"  查询结果: {result}")
        
        print("\n[步骤4] 格式化答案")
        print("-"*40)
        answers = self.answer_formatter.match_answer(cyphers)
        final_answer = "".join(answers)
        print(f"\n  格式化后的答案: {final_answer}")
        
        print(f"\n[最终回答]")
        print("-"*40)
        print(f"  {final_answer}")
        
        self.assertIn("布洛芬", final_answer)
        self.assertIn("感冒", final_answer)
        print("\n✅ 测试通过!")

    def test_05_department_search_flow(self):
        """测试5: 科室搜索流程（前端departsearch视图逻辑）"""
        self.print_separator("测试5: 科室搜索流程")
        
        department = "内科"
        print(f"\n用户选择科室: {department}")
        
        print("\n[步骤1] 获取所有科室列表")
        print("-"*40)
        query = "MATCH (n:Department) RETURN n.name"
        print(f"  执行查询: {query}")
        result = self.graph.run(query).data()
        departments = [r['n.name'] for r in result]
        print(f"  所有科室: {departments}")
        
        print("\n[步骤2] 按科室查询疾病")
        print("-"*40)
        query = "MATCH (n:Disease)-[r:DEPARTMENT_IS]->(m:Department) where m.name='内科' return n"
        print(f"  执行查询: {query}")
        result = self.graph.run(query).data()
        
        diseases = []
        altername = []
        inspect = []
        introduction = []
        population = []
        treatment = []
        
        print(f"\n  查询结果:")
        for r in result:
            rs = r['n']
            diseases.append(rs['name'])
            altername.append(rs.get('altername', ''))
            inspect.append(rs.get('inspect', ''))
            introduction.append(rs.get('introduction', ''))
            population.append(rs.get('population', ''))
            treatment.append(rs.get('treatment', ''))
            print(f"    疾病: {rs['name']}")
            print(f"      别名: {rs.get('altername', 'N/A')}")
            print(f"      简介: {rs.get('introduction', 'N/A')[:50]}...")
        
        print(f"\n[步骤3] 格式化展示数据")
        print("-"*40)
        info = list(zip(diseases, altername, inspect, introduction, population, treatment))
        print(f"\n  内科疾病列表（共{len(info)}个）:")
        for i, (disease, alt, insp, intro, pop, treat) in enumerate(info, 1):
            print(f"\n  【{i}】{disease}")
            print(f"      别名: {alt or '无'}")
            print(f"      简介: {intro or '无'}")
            print(f"      易感人群: {pop or '无'}")
            print(f"      检查项目: {insp or '无'}")
            print(f"      治疗方法: {treat or '无'}")
        
        self.assertIn("感冒", diseases)
        self.assertIn("高血压", diseases)
        self.assertIn("湿疹", diseases)
        print("\n✅ 测试通过!")

    def test_06_multi_question_flow(self):
        """测试6: 多问题类型查询流程"""
        self.print_separator("测试6: 多问题类型查询")
        
        question = "感冒是什么病？有什么症状？"
        print(f"\n用户问题: {question}")
        
        print("\n[步骤1] 问题分析")
        print("-"*40)
        print("  提取到的实体: {'感冒': 'disease'}")
        print("  识别的问题类型: ['disease_intro', 'disease_symptom']")
        print("    - '是什么' -> 疾病简介")
        print("    - '症状' -> 疾病症状")
        
        question_data = {
            'word_dict': {'感冒': 'disease'},
            'question_types': ['disease_intro', 'disease_symptom']
        }
        
        print("\n[步骤2] 生成Cypher查询")
        print("-"*40)
        cyphers = self.cypher_generator.transfer(question_data)
        print(f"  生成了 {len(cyphers)} 个Cypher查询:")
        for c in cyphers:
            print(f"\n    问题类型: {c['question_type']}")
            for m in c['match']:
                print(f"    Cypher: {m}")
        
        print("\n[步骤3] 执行数据库查询")
        print("-"*40)
        all_results = []
        for cypher in cyphers:
            for query in cypher['match']:
                print(f"\n  执行查询: {query}")
                result = self.graph.run(query).data()
                all_results.extend(result)
                print(f"  查询结果: {result}")
        
        print("\n[步骤4] 格式化答案")
        print("-"*40)
        answers = self.answer_formatter.match_answer(cyphers)
        final_answer = "".join(answers)
        print(f"\n  格式化后的答案:")
        for i, ans in enumerate(answers, 1):
            print(f"    答案{i}: {ans}")
        
        print(f"\n[最终回答]")
        print("-"*40)
        print(f"  {final_answer}")
        
        self.assertIn("感冒", final_answer)
        self.assertIn("呼吸道", final_answer)
        self.assertTrue(any(s in final_answer for s in ['咳嗽', '发烧', '头痛']))
        print("\n✅ 测试通过!")

    def test_07_disease_complication_flow(self):
        """测试7: 疾病并发症查询流程"""
        self.print_separator("测试7: 疾病并发症查询")
        
        question = "感冒有什么并发症？"
        print(f"\n用户问题: {question}")
        
        print("\n[步骤1] 问题分析")
        print("-"*40)
        print("  提取到的实体: {'感冒': 'disease'}")
        print("  识别的问题类型: ['disease_complication'] (关键词: '并发症')")
        
        question_data = {
            'word_dict': {'感冒': 'disease'},
            'question_types': ['disease_complication']
        }
        
        print("\n[步骤2] 生成Cypher查询")
        print("-"*40)
        cyphers = self.cypher_generator.transfer(question_data)
        for c in cyphers:
            print(f"  问题类型: {c['question_type']}")
            for m in c['match']:
                print(f"  Cypher: {m}")
        
        print("\n[步骤3] 执行数据库查询")
        print("-"*40)
        for cypher in cyphers:
            for query in cypher['match']:
                print(f"\n  执行查询: {query}")
                result = self.graph.run(query).data()
                print(f"  查询结果: {result}")
        
        print("\n[步骤4] 格式化答案")
        print("-"*40)
        answers = self.answer_formatter.match_answer(cyphers)
        final_answer = "".join(answers)
        print(f"\n  格式化后的答案: {final_answer}")
        
        print(f"\n[最终回答]")
        print("-"*40)
        print(f"  {final_answer}")
        
        self.assertIn("感冒", final_answer)
        self.assertIn("肺炎", final_answer)
        print("\n✅ 测试通过!")

    def test_08_disease_department_flow(self):
        """测试8: 疾病所属科室查询流程"""
        self.print_separator("测试8: 疾病所属科室查询")
        
        question = "感冒挂什么科？"
        print(f"\n用户问题: {question}")
        
        print("\n[步骤1] 问题分析")
        print("-"*40)
        print("  提取到的实体: {'感冒': 'disease'}")
        print("  识别的问题类型: ['disease_dept'] (关键词: '挂什么科')")
        
        question_data = {
            'word_dict': {'感冒': 'disease'},
            'question_types': ['disease_dept']
        }
        
        print("\n[步骤2] 生成Cypher查询")
        print("-"*40)
        cyphers = self.cypher_generator.transfer(question_data)
        for c in cyphers:
            print(f"  问题类型: {c['question_type']}")
            for m in c['match']:
                print(f"  Cypher: {m}")
        
        print("\n[步骤3] 执行数据库查询")
        print("-"*40)
        for cypher in cyphers:
            for query in cypher['match']:
                print(f"\n  执行查询: {query}")
                result = self.graph.run(query).data()
                print(f"  查询结果: {result}")
        
        print("\n[步骤4] 格式化答案")
        print("-"*40)
        answers = self.answer_formatter.match_answer(cyphers)
        final_answer = "".join(answers)
        print(f"\n  格式化后的答案: {final_answer}")
        
        print(f"\n[最终回答]")
        print("-"*40)
        print(f"  {final_answer}")
        
        self.assertIn("感冒", final_answer)
        self.assertTrue(any(d in final_answer for d in ['内科', '呼吸科']))
        print("\n✅ 测试通过!")

    def test_09_headache_symptom_flow(self):
        """测试9: 头痛症状查疾病（多疾病匹配）"""
        self.print_separator("测试9: 头痛症状查疾病")
        
        question = "头痛可能是什么病？"
        print(f"\n用户问题: {question}")
        
        print("\n[步骤1] 问题分析")
        print("-"*40)
        print("  提取到的实体: {'头痛': 'symptom'}")
        print("  识别的问题类型: ['symptom_disease'] (关键词: '什么病')")
        
        question_data = {
            'word_dict': {'头痛': 'symptom'},
            'question_types': ['symptom_disease']
        }
        
        print("\n[步骤2] 生成Cypher查询")
        print("-"*40)
        cyphers = self.cypher_generator.transfer(question_data)
        for c in cyphers:
            print(f"  问题类型: {c['question_type']}")
            for m in c['match']:
                print(f"  Cypher: {m}")
        
        print("\n[步骤3] 执行数据库查询")
        print("-"*40)
        for cypher in cyphers:
            for query in cypher['match']:
                print(f"\n  执行查询: {query}")
                result = self.graph.run(query).data()
                print(f"  查询结果: {result}")
        
        print("\n[步骤4] 格式化答案")
        print("-"*40)
        answers = self.answer_formatter.match_answer(cyphers)
        final_answer = "".join(answers)
        print(f"\n  格式化后的答案: {final_answer}")
        
        print(f"\n[最终回答]")
        print("-"*40)
        print(f"  {final_answer}")
        
        self.assertIn("头痛", final_answer)
        self.assertIn("感冒", final_answer)
        self.assertIn("高血压", final_answer)
        print("\n✅ 测试通过!")

    def test_10_knowledge_graph_interaction(self):
        """测试10: 知识图谱交互（前端graph视图逻辑）"""
        self.print_separator("测试10: 知识图谱交互")
        
        print("\n[步骤1] 获取初始显示节点（所有疾病）")
        print("-"*40)
        query = "MATCH (n:Disease) RETURN n.name LIMIT 10"
        print(f"  执行查询: {query}")
        result = self.graph.run(query).data()
        diseases = [r['n.name'] for r in result]
        print(f"  初始显示疾病节点: {diseases}")
        
        print("\n[步骤2] 点击节点'感冒'，获取其邻居节点")
        print("-"*40)
        node_name = "感冒"
        query = """
        MATCH (n {name: $name})-[r]-(m)
        RETURN type(r) as rel_type, labels(m) as node_labels, m.name as node_name
        """
        print(f"  执行查询: {query.replace('$name', f'\"{node_name}\"')}")
        result = self.graph.run(query, name=node_name).data()
        
        print(f"\n  节点 '{node_name}' 的邻居:")
        for record in result:
            rel_type = record['rel_type']
            node_labels = record['node_labels']
            node_name2 = record['node_name']
            
            rel_name_map = {
                'HAS_SYMPTOM': '有症状',
                'DEPARTMENT_IS': '属于科室',
                'HAS_DRUG': '可用药物',
                'HAS_COMPLICATION': '可能并发症'
            }
            rel_display = rel_name_map.get(rel_type, rel_type)
            print(f"    [{rel_display}] -> {node_name2} ({node_labels})")
        
        print("\n[步骤3] 搜索包含'感冒'的节点")
        print("-"*40)
        keyword = "感冒"
        query = """
        MATCH (n)
        WHERE n.name CONTAINS $keyword
        RETURN labels(n) as node_labels, n.name as node_name
        LIMIT 10
        """
        print(f"  搜索关键字: '{keyword}'")
        result = self.graph.run(query, keyword=keyword).data()
        print(f"  搜索结果:")
        for record in result:
            print(f"    {record['node_name']} ({record['node_labels']})")
        
        print("\n[步骤4] 查询'感冒'到'咳嗽'的最短路径")
        print("-"*40)
        start_node = "感冒"
        end_node = "咳嗽"
        query = """
        MATCH path = shortestPath((n {name: $start})-[*]-(m {name: $end}))
        RETURN path
        """
        print(f"  查询路径: {start_node} -> {end_node}")
        result = self.graph.run(query, start=start_node, end=end_node).data()
        
        if result:
            path = result[0]['path']
            print(f"  最短路径存在: {path}")
            
            relationships = list(path.relationships)
            nodes = list(path.nodes)
            print(f"\n  路径详情:")
            for i, node in enumerate(nodes):
                if i < len(relationships):
                    rel = relationships[i]
                    print(f"    {dict(node)['name']} --[{type(rel).__name__}]-->", end=" ")
                else:
                    print(f"    {dict(node)['name']}")
        else:
            print(f"  未找到路径")
        
        print("\n✅ 测试通过!")


if __name__ == '__main__':
    unittest.main(verbosity=2)
