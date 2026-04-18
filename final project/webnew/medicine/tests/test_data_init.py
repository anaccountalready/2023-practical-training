from py2neo import Graph, Node, Relationship

NEO4J_URI = 'neo4j+s://32ae448c.databases.neo4j.io'
NEO4J_USERNAME = '32ae448c'
NEO4J_PASSWORD = '3twNGFRcDw3GaQNrGxK6QGNSYZB_i9QRGnUIAg_qeM0'

def init_test_data():
    """初始化测试数据到Neo4j"""
    print("正在连接Neo4j数据库...")
    graph = Graph(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))
    
    print("清空现有数据...")
    graph.run("MATCH (n) DETACH DELETE n")
    
    print("创建测试节点...")
    
    disease1 = Node("Disease", 
                    name="湿疹",
                    introduction="湿疹是由多种内外因素引起的瘙痒剧烈的一种皮肤炎症反应。",
                    altername="湿疮",
                    population="所有人群",
                    inspect="血常规,皮肤活检",
                    treatment="药物治疗,避免诱因")
    
    disease2 = Node("Disease",
                    name="感冒",
                    introduction="感冒是一种常见的急性上呼吸道病毒性感染性疾病。",
                    altername="伤风",
                    population="所有人群",
                    inspect="血常规,胸片",
                    treatment="休息,多喝水,药物治疗")
    
    disease3 = Node("Disease",
                    name="高血压",
                    introduction="高血压是指以体循环动脉血压增高为主要特征的临床综合征。",
                    altername="原发性高血压",
                    population="中老年人",
                    inspect="血压测量,心电图",
                    treatment="药物治疗,生活方式改变")
    
    symptom1 = Node("Symptom", name="瘙痒")
    symptom2 = Node("Symptom", name="皮疹")
    symptom3 = Node("Symptom", name="咳嗽")
    symptom4 = Node("Symptom", name="发烧")
    symptom5 = Node("Symptom", name="头痛")
    symptom6 = Node("Symptom", name="头晕")
    
    dept1 = Node("Department", name="皮肤科")
    dept2 = Node("Department", name="内科")
    dept3 = Node("Department", name="呼吸科")
    dept4 = Node("Department", name="心血管内科")
    
    drug1 = Node("Drug", name="氯雷他定")
    drug2 = Node("Drug", name="糠酸莫米松乳膏")
    drug3 = Node("Drug", name="布洛芬")
    drug4 = Node("Drug", name="阿莫西林")
    drug5 = Node("Drug", name="硝苯地平")
    
    complication1 = Node("Disease", name="肺炎")
    complication2 = Node("Disease", name="脑出血")
    complication3 = Node("Disease", name="皮肤感染")
    
    print("创建节点到数据库...")
    graph.create(disease1)
    graph.create(disease2)
    graph.create(disease3)
    graph.create(symptom1)
    graph.create(symptom2)
    graph.create(symptom3)
    graph.create(symptom4)
    graph.create(symptom5)
    graph.create(symptom6)
    graph.create(dept1)
    graph.create(dept2)
    graph.create(dept3)
    graph.create(dept4)
    graph.create(drug1)
    graph.create(drug2)
    graph.create(drug3)
    graph.create(drug4)
    graph.create(drug5)
    graph.create(complication1)
    graph.create(complication2)
    graph.create(complication3)
    
    print("创建关系...")
    
    graph.create(Relationship(disease1, "HAS_SYMPTOM", symptom1, name="症状"))
    graph.create(Relationship(disease1, "HAS_SYMPTOM", symptom2, name="症状"))
    graph.create(Relationship(disease2, "HAS_SYMPTOM", symptom3, name="症状"))
    graph.create(Relationship(disease2, "HAS_SYMPTOM", symptom4, name="症状"))
    graph.create(Relationship(disease2, "HAS_SYMPTOM", symptom5, name="症状"))
    graph.create(Relationship(disease3, "HAS_SYMPTOM", symptom5, name="症状"))
    graph.create(Relationship(disease3, "HAS_SYMPTOM", symptom6, name="症状"))
    
    graph.create(Relationship(disease1, "DEPARTMENT_IS", dept1, name="所属科室"))
    graph.create(Relationship(disease1, "DEPARTMENT_IS", dept2, name="所属科室"))
    graph.create(Relationship(disease2, "DEPARTMENT_IS", dept2, name="所属科室"))
    graph.create(Relationship(disease2, "DEPARTMENT_IS", dept3, name="所属科室"))
    graph.create(Relationship(disease3, "DEPARTMENT_IS", dept2, name="所属科室"))
    graph.create(Relationship(disease3, "DEPARTMENT_IS", dept4, name="所属科室"))
    
    graph.create(Relationship(disease1, "HAS_DRUG", drug1, name="药品"))
    graph.create(Relationship(disease1, "HAS_DRUG", drug2, name="药品"))
    graph.create(Relationship(disease2, "HAS_DRUG", drug3, name="药品"))
    graph.create(Relationship(disease2, "HAS_DRUG", drug4, name="药品"))
    graph.create(Relationship(disease3, "HAS_DRUG", drug5, name="药品"))
    
    graph.create(Relationship(disease1, "HAS_COMPLICATION", complication3, name="并发症"))
    graph.create(Relationship(disease2, "HAS_COMPLICATION", complication1, name="并发症"))
    graph.create(Relationship(disease3, "HAS_COMPLICATION", complication2, name="并发症"))
    
    print("验证数据...")
    result = graph.run("MATCH (n) RETURN count(n) as count")
    for record in result:
        print(f"总节点数: {record['count']}")
    
    result2 = graph.run("MATCH ()-[r]->() RETURN count(r) as count")
    for record in result2:
        print(f"总关系数: {record['count']}")
    
    print("\n测试数据初始化完成！")
    print("\n创建的测试数据:")
    print("  疾病: 湿疹, 感冒, 高血压, 肺炎, 脑出血, 皮肤感染")
    print("  症状: 瘙痒, 皮疹, 咳嗽, 发烧, 头痛, 头晕")
    print("  科室: 皮肤科, 内科, 呼吸科, 心血管内科")
    print("  药品: 氯雷他定, 糠酸莫米松乳膏, 布洛芬, 阿莫西林, 硝苯地平")

if __name__ == "__main__":
    init_test_data()
