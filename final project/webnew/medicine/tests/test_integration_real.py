import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from py2neo import Graph

NEO4J_URI = 'neo4j+s://32ae448c.databases.neo4j.io'
NEO4J_USERNAME = '32ae448c'
NEO4J_PASSWORD = '3twNGFRcDw3GaQNrGxK6QGNSYZB_i9QRGnUIAg_qeM0'


class TestNeo4jConnection(unittest.TestCase):
    """测试Neo4j数据库连接"""

    def test_connection(self):
        """测试数据库连接"""
        graph = Graph(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))
        result = graph.run("MATCH (n) RETURN count(n) as count")
        count = result.evaluate()
        self.assertGreater(count, 0)
        print(f"数据库节点数量: {count}")

    def test_node_labels(self):
        """测试节点标签"""
        graph = Graph(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))
        result = graph.run("MATCH (n) RETURN DISTINCT labels(n) as labels")
        labels = [record["labels"] for record in result]
        print(f"节点标签: {labels}")
        self.assertTrue(any("Disease" in label for label in labels))
        self.assertTrue(any("Symptom" in label for label in labels))
        self.assertTrue(any("Department" in label for label in labels))
        self.assertTrue(any("Drug" in label for label in labels))


class TestDiseaseQueries(unittest.TestCase):
    """测试疾病相关的Cypher查询"""

    def setUp(self):
        """设置数据库连接"""
        self.graph = Graph(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))

    def test_disease_intro_query(self):
        """测试疾病简介查询"""
        query = "MATCH (n:Disease) where n.name = '感冒' return n.name, n.introduction"
        result = self.graph.run(query).data()
        
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['n.name'], '感冒')
        self.assertIn('感冒', result[0]['n.introduction'])
        print(f"\n疾病简介查询结果:")
        print(f"  疾病: {result[0]['n.name']}")
        print(f"  简介: {result[0]['n.introduction']}")

    def test_disease_symptom_query(self):
        """测试疾病症状查询"""
        query = "MATCH (n:Disease)-[r:HAS_SYMPTOM]-(m:Symptom) where n.name = '感冒' return n.name, m.name"
        result = self.graph.run(query).data()
        
        self.assertGreater(len(result), 0)
        symptoms = [r['m.name'] for r in result]
        print(f"\n疾病症状查询结果:")
        print(f"  疾病: {result[0]['n.name']}")
        print(f"  症状: {symptoms}")
        self.assertIn('咳嗽', symptoms)
        self.assertIn('发烧', symptoms)

    def test_disease_department_query(self):
        """测试疾病科室查询"""
        query = "MATCH (n:Disease)-[r:DEPARTMENT_IS]-(m:Department) where n.name = '感冒' return n.name, m.name"
        result = self.graph.run(query).data()
        
        self.assertGreater(len(result), 0)
        departments = [r['m.name'] for r in result]
        print(f"\n疾病科室查询结果:")
        print(f"  疾病: {result[0]['n.name']}")
        print(f"  科室: {departments}")
        self.assertIn('内科', departments)

    def test_disease_drug_query(self):
        """测试疾病药物查询"""
        query = "MATCH (n:Disease)-[r:HAS_DRUG]-(m:Drug) where n.name = '感冒' return n.name, m.name"
        result = self.graph.run(query).data()
        
        self.assertGreater(len(result), 0)
        drugs = [r['m.name'] for r in result]
        print(f"\n疾病药物查询结果:")
        print(f"  疾病: {result[0]['n.name']}")
        print(f"  药物: {drugs}")
        self.assertIn('布洛芬', drugs)
        self.assertIn('阿莫西林', drugs)

    def test_disease_complication_query(self):
        """测试疾病并发症查询"""
        query = "MATCH (n:Disease)-[r:HAS_COMPLICATION]-(m:Disease) where n.name = '感冒' return n.name, m.name"
        result = self.graph.run(query).data()
        
        self.assertGreater(len(result), 0)
        complications = [r['m.name'] for r in result]
        print(f"\n疾病并发症查询结果:")
        print(f"  疾病: {result[0]['n.name']}")
        print(f"  并发症: {complications}")
        self.assertIn('肺炎', complications)

    def test_disease_treatment_query(self):
        """测试疾病治疗方法查询"""
        query = "MATCH (n:Disease) where n.name = '感冒' return n.name, n.treatment"
        result = self.graph.run(query).data()
        
        self.assertEqual(len(result), 1)
        print(f"\n疾病治疗方法查询结果:")
        print(f"  疾病: {result[0]['n.name']}")
        print(f"  治疗方法: {result[0]['n.treatment']}")
        self.assertIn('休息', result[0]['n.treatment'])


class TestSymptomToDiseaseQueries(unittest.TestCase):
    """测试症状查疾病的Cypher查询"""

    def setUp(self):
        """设置数据库连接"""
        self.graph = Graph(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))

    def test_symptom_to_disease_query(self):
        """测试症状查疾病"""
        query = "MATCH (n:Disease)-[r:HAS_SYMPTOM]-(m:Symptom) where m.name = '咳嗽' return n.name, m.name limit 25"
        result = self.graph.run(query).data()
        
        self.assertGreater(len(result), 0)
        diseases = [r['n.name'] for r in result]
        print(f"\n症状查疾病查询结果:")
        print(f"  症状: {result[0]['m.name']}")
        print(f"  可能的疾病: {diseases}")
        self.assertIn('感冒', diseases)

    def test_symptom_headache_to_disease(self):
        """测试头痛症状查疾病"""
        query = "MATCH (n:Disease)-[r:HAS_SYMPTOM]-(m:Symptom) where m.name = '头痛' return n.name, m.name limit 25"
        result = self.graph.run(query).data()
        
        self.assertGreater(len(result), 0)
        diseases = [r['n.name'] for r in result]
        print(f"\n头痛症状查疾病结果:")
        print(f"  症状: 头痛")
        print(f"  可能的疾病: {diseases}")
        self.assertIn('感冒', diseases)
        self.assertIn('高血压', diseases)


class TestDrugToDiseaseQueries(unittest.TestCase):
    """测试药品查疾病的Cypher查询"""

    def setUp(self):
        """设置数据库连接"""
        self.graph = Graph(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))

    def test_drug_to_disease_query(self):
        """测试药品查疾病"""
        query = "MATCH (n:Disease)-[r:HAS_DRUG]-(m:Drug) where m.name = '布洛芬' return n.name, m.name limit 25"
        result = self.graph.run(query).data()
        
        self.assertGreater(len(result), 0)
        diseases = [r['n.name'] for r in result]
        print(f"\n药品查疾病查询结果:")
        print(f"  药品: {result[0]['m.name']}")
        print(f"  可治疗的疾病: {diseases}")
        self.assertIn('感冒', diseases)

    def test_amoxicillin_to_disease(self):
        """测试阿莫西林查疾病"""
        query = "MATCH (n:Disease)-[r:HAS_DRUG]-(m:Drug) where m.name = '阿莫西林' return n.name, m.name limit 25"
        result = self.graph.run(query).data()
        
        self.assertGreater(len(result), 0)
        diseases = [r['n.name'] for r in result]
        print(f"\n阿莫西林查疾病结果:")
        print(f"  药品: 阿莫西林")
        print(f"  可治疗的疾病: {diseases}")
        self.assertIn('感冒', diseases)


class TestDepartmentSearch(unittest.TestCase):
    """测试科室搜索功能"""

    def setUp(self):
        """设置数据库连接"""
        self.graph = Graph(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))

    def test_get_all_departments(self):
        """测试获取所有科室"""
        query = "MATCH (n:Department) return n.name"
        result = self.graph.run(query).data()
        
        departments = [r['n.name'] for r in result]
        print(f"\n所有科室: {departments}")
        self.assertGreater(len(departments), 0)
        self.assertIn('内科', departments)
        self.assertIn('皮肤科', departments)

    def test_get_diseases_by_department(self):
        """测试按科室查询疾病"""
        query = "MATCH (n:Disease)-[r:DEPARTMENT_IS]->(m:Department) where m.name='内科' return n"
        result = self.graph.run(query).data()
        
        diseases = [r['n']['name'] for r in result]
        print(f"\n内科的疾病: {diseases}")
        self.assertGreater(len(diseases), 0)
        self.assertIn('感冒', diseases)
        self.assertIn('高血压', diseases)

    def test_search_disease_in_department(self):
        """测试在科室中搜索特定疾病"""
        query = "MATCH (n:Disease)-[r:DEPARTMENT_IS]->(m:Department) where m.name='内科' and n.name contains '感冒' return n"
        result = self.graph.run(query).data()
        
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['n']['name'], '感冒')
        print(f"\n搜索结果: 感冒")


class TestCompleteQASystem(unittest.TestCase):
    """测试完整的问答系统流程"""

    def setUp(self):
        """设置数据库连接"""
        self.graph = Graph(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))

    def test_complete_disease_intro_flow(self):
        """测试完整的疾病简介问答流程"""
        print("\n" + "="*60)
        print("测试: 疾病简介问答流程")
        print("="*60)
        
        question = "感冒是什么病？"
        print(f"\n用户问题: {question}")
        
        cypher = "MATCH (n:Disease) where n.name = '感冒' return n.name, n.introduction"
        result = self.graph.run(cypher).data()
        
        if result:
            disease = result[0]['n.name']
            intro = result[0]['n.introduction']
            answer = f'{disease}的简介如下：{intro}'
            print(f"系统回答: {answer}")
            self.assertIn('感冒', answer)
            self.assertIn('呼吸道', answer)
        else:
            self.fail("未找到疾病信息")

    def test_complete_disease_symptom_flow(self):
        """测试完整的疾病症状问答流程"""
        print("\n" + "="*60)
        print("测试: 疾病症状问答流程")
        print("="*60)
        
        question = "感冒有什么症状？"
        print(f"\n用户问题: {question}")
        
        cypher = "MATCH (n:Disease)-[r:HAS_SYMPTOM]-(m:Symptom) where n.name = '感冒' return n.name, m.name"
        result = self.graph.run(cypher).data()
        
        if result:
            disease = result[0]['n.name']
            symptoms = [r['m.name'] for r in result]
            answer = f'{disease}的症状有：{"；".join(list(set(symptoms)))}'
            print(f"系统回答: {answer}")
            self.assertIn('感冒', answer)
            self.assertIn('咳嗽', answer)
            self.assertIn('发烧', answer)
        else:
            self.fail("未找到症状信息")

    def test_complete_symptom_to_disease_flow(self):
        """测试完整的症状查疾病问答流程"""
        print("\n" + "="*60)
        print("测试: 症状查疾病问答流程")
        print("="*60)
        
        question = "咳嗽是什么病？"
        print(f"\n用户问题: {question}")
        
        cypher = "MATCH (n:Disease)-[r:HAS_SYMPTOM]-(m:Symptom) where m.name = '咳嗽' return n.name, m.name limit 25"
        result = self.graph.run(cypher).data()
        
        if result:
            symptom = result[0]['m.name']
            diseases = [r['n.name'] for r in result]
            answer = f'{symptom}的症状可能是因为如下疾病：{"；".join(list(set(diseases)))}。关于治疗方式，请进一步查询。'
            print(f"系统回答: {answer}")
            self.assertIn('咳嗽', answer)
            self.assertIn('感冒', answer)
        else:
            self.fail("未找到疾病信息")

    def test_complete_drug_to_disease_flow(self):
        """测试完整的药品查疾病问答流程"""
        print("\n" + "="*60)
        print("测试: 药品查疾病问答流程")
        print("="*60)
        
        question = "布洛芬能治什么病？"
        print(f"\n用户问题: {question}")
        
        cypher = "MATCH (n:Disease)-[r:HAS_DRUG]-(m:Drug) where m.name = '布洛芬' return n.name, m.name limit 25"
        result = self.graph.run(cypher).data()
        
        if result:
            drug = result[0]['m.name']
            diseases = [r['n.name'] for r in result]
            answer = f'{drug}可以治疗的疾病有：{"；".join(list(set(diseases)))}'
            print(f"系统回答: {answer}")
            self.assertIn('布洛芬', answer)
            self.assertIn('感冒', answer)
        else:
            self.fail("未找到疾病信息")

    def test_complete_department_search_flow(self):
        """测试完整的科室搜索流程"""
        print("\n" + "="*60)
        print("测试: 科室搜索流程")
        print("="*60)
        
        department = "内科"
        print(f"\n用户选择科室: {department}")
        
        cypher = "MATCH (n:Disease)-[r:DEPARTMENT_IS]->(m:Department) where m.name='内科' return n"
        result = self.graph.run(cypher).data()
        
        if result:
            diseases = [r['n']['name'] for r in result]
            print(f"内科疾病列表: {diseases}")
            self.assertGreater(len(diseases), 0)
            self.assertIn('感冒', diseases)
            self.assertIn('高血压', diseases)
            self.assertIn('湿疹', diseases)
        else:
            self.fail("未找到疾病信息")


class TestKnowledgeGraphInteraction(unittest.TestCase):
    """测试知识图谱交互（模拟前端图谱操作）"""

    def setUp(self):
        """设置数据库连接"""
        self.graph = Graph(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))

    def test_get_initial_nodes(self):
        """测试获取初始显示节点"""
        print("\n" + "="*60)
        print("测试: 知识图谱初始节点")
        print("="*60)
        
        query = "MATCH (n:Disease) RETURN n.name LIMIT 10"
        result = self.graph.run(query).data()
        
        nodes = [r['n.name'] for r in result]
        print(f"\n初始显示疾病节点: {nodes}")
        self.assertGreater(len(nodes), 0)
        self.assertIn('感冒', nodes)

    def test_get_node_neighbors(self):
        """测试获取节点邻居"""
        print("\n" + "="*60)
        print("测试: 知识图谱节点邻居查询")
        print("="*60)
        
        node_name = "感冒"
        query = """
        MATCH (n {name: $name})-[r]-(m)
        RETURN type(r) as rel_type, labels(m) as node_labels, m.name as node_name
        """
        result = self.graph.run(query, name=node_name).data()
        
        print(f"\n节点 '{node_name}' 的邻居:")
        for record in result:
            print(f"  关系: {record['rel_type']}, 节点类型: {record['node_labels']}, 节点名: {record['node_name']}")
        
        self.assertGreater(len(result), 0)
        
        rel_types = [r['rel_type'] for r in result]
        self.assertIn('HAS_SYMPTOM', rel_types)
        self.assertIn('DEPARTMENT_IS', rel_types)
        self.assertIn('HAS_DRUG', rel_types)

    def test_search_node_by_keyword(self):
        """测试按关键字搜索节点"""
        print("\n" + "="*60)
        print("测试: 知识图谱关键字搜索")
        print("="*60)
        
        keyword = "感冒"
        query = """
        MATCH (n)
        WHERE n.name CONTAINS $keyword
        RETURN labels(n) as node_labels, n.name as node_name
        LIMIT 10
        """
        result = self.graph.run(query, keyword=keyword).data()
        
        print(f"\n搜索关键字 '{keyword}' 的结果:")
        for record in result:
            print(f"  节点类型: {record['node_labels']}, 节点名: {record['node_name']}")
        
        self.assertGreater(len(result), 0)
        
        node_names = [r['node_name'] for r in result]
        self.assertIn('感冒', node_names)

    def test_get_path_between_nodes(self):
        """测试获取节点间的路径"""
        print("\n" + "="*60)
        print("测试: 知识图谱路径查询")
        print("="*60)
        
        start_node = "感冒"
        end_node = "咳嗽"
        query = """
        MATCH path = shortestPath((n {name: $start})-[*]-(m {name: $end}))
        RETURN path
        """
        result = self.graph.run(query, start=start_node, end=end_node).data()
        
        print(f"\n'{start_node}' 到 '{end_node}' 的最短路径:")
        if result:
            path = result[0]['path']
            print(f"  路径存在: {path}")
        else:
            print("  未找到直接路径")
        
        self.assertGreater(len(result), 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
