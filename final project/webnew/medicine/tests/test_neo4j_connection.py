from py2neo import Graph

NEO4J_URI = 'neo4j+s://32ae448c.databases.neo4j.io'
NEO4J_USERNAME = '32ae448c'
NEO4J_PASSWORD = '3twNGFRcDw3GaQNrGxK6QGNSYZB_i9QRGnUIAg_qeM0'

try:
    print("正在连接Neo4j数据库...")
    graph = Graph(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))
    print('连接成功！')
    
    result = graph.run('MATCH (n) RETURN count(n) as count')
    for record in result:
        print(f'节点数量: {record["count"]}')
    
    result2 = graph.run('MATCH (n) RETURN labels(n) as labels, count(*) as count')
    print("\n按标签统计节点:")
    for record in result2:
        print(f'  标签 {record["labels"]}: {record["count"]} 个节点')
        
except Exception as e:
    print(f'连接失败: {e}')
    import traceback
    traceback.print_exc()
