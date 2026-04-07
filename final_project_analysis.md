# Final Project 项目分析报告

## 1. 项目架构

### 1.1 整体架构

本项目是一个基于 Django 的医疗知识问答系统，采用了前后端分离的架构模式，主要由以下几个模块组成：

| 模块 | 目录 | 功能 |
|------|------|------|
| 数据爬取 | Scrapy39/ | 使用 Scrapy 框架爬取医疗相关数据 |
| 数据处理 | cut_data/ | 处理爬取的数据，生成结构化数据 |
| 核心问答 | webnew/medicine/searchqa/ | 实现问答逻辑，包括实体提取、问题分类、查询生成和答案生成 |
| Web 界面 | webnew/medicine/templates/ | 提供用户交互界面，包括搜索页面和图数据库可视化页面 |
| 数据存储 | Neo4j 图数据库 | 存储医疗知识图谱，包括疾病、症状、药物等实体及其关系 |

### 1.2 技术栈

- **后端**：Python、Django、py2neo
- **前端**：HTML、CSS、JavaScript、Neovis.js
- **数据库**：Neo4j 图数据库
- **自然语言处理**：Jieba、SentenceTransformer
- **数据爬取**：Scrapy

## 2. 核心问答逻辑

### 2.1 问答流程

1. **用户输入问题**：用户在搜索框中输入医疗相关问题
2. **实体提取**：使用 AC 自动机从问题中提取疾病、症状、药物等实体
3. **问题分类**：根据疑问词和实体类型确定问题类型
4. **生成查询**：根据问题类型生成对应的 Cypher 查询语句
5. **执行查询**：执行 Cypher 查询获取答案
6. **格式化答案**：将查询结果格式化为自然语言回答
7. **返回答案**：将答案展示给用户

### 2.2 核心模块分析

#### 2.2.1 实体提取（Question_Match 类）

- **实现原理**：使用 AC 自动机（Aho-Corasick algorithm）从问题中提取实体
- **实体类型**：疾病（disease）、症状（symptom）、药物（drug）
- **实体来源**：从 CSV 文件中加载实体列表
- **相似性匹配**：当没有精确匹配到实体时，使用 SentenceTransformer 模型计算语义相似度，提供相似实体建议

```python
# 实体提取核心代码 - 位于 webnew/medicine/searchqa/question_match.py:80-92
# 从问句中提取实体
def extract_words(self, question):
    ques_word_list = []
    for i in self.actree.iter(question):
        ques_word_list.append(i[1][1])
    # 在匹配出的实体中，如果有短的词存在长的词中，去掉短的词
    short_words = []
    for i1 in ques_word_list:
        for i2 in ques_word_list:
            if i1 in i2 and i1 != i2:
                short_words.append(i1)
    final_ques_word_list = [i for i in ques_word_list if i not in short_words]
    ques_word_dict = {i: self.worddict.get(i) for i in final_ques_word_list}
    return ques_word_dict
```

#### 2.2.2 问题分类（Question_Match 类）

- **分类依据**：基于疑问词和实体类型
- **问题类型**：
  - disease_intro：疾病简介
  - disease_dept：疾病所属科室
  - disease_cause：疾病病因
  - disease_symptom：疾病症状
  - disease_check：疾病检查项目
  - disease_drug：疾病治疗药物
  - disease_treat：疾病治疗方法
  - disease_complication：疾病并发症
  - symptom_disease：症状对应的疾病
  - drug_disease：药物可治疗的疾病
  - disease_others：其他疾病相关问题
  - symptom_others：其他症状相关问题
  - drug_others：其他药物相关问题
  - no match entity：无匹配实体

```python
# 问题分类核心代码 - 位于 webnew/medicine/searchqa/question_match.py:101-193
def match(self, question):
    question_data = {}
    ques_word_dict = self.extract_words(question)
    question_data['word_dict'] = ques_word_dict
    question_types = []
    no_entity = ""
    # 如果没有检索到任何实体，开始相似度查询
    if not ques_word_dict:
        queries = []
        words = pseg.cut(question)
        for word, flag in words:
            if (flag == 'x' or flag == 'n') and len(word) > 1:
                queries.append(word)
        # print(queries)
        no_entity ="没有精准查询到您输入的内容，请确保输入了正确的专有名词。"

        number_top_matches = 5
        query_embeddings = self.model.encode(queries)
        for query, query_embedding in zip(queries, query_embeddings):
            no_entity +="您想要查询的是否是："+ query
            # 搜索是否有名字包含输入内容的实体
            similar_word_list = []
            for item in self.wordlist:
                if re.match('.*' + query + '.*', item):
                    similar_word_list.append(item)
            no_entity += "- 数据库中包含您输入内容的 {} 个词如下：".format(len(similar_word_list))
            no_entity += '，'.join(str(i) for i in similar_word_list)
            # 搜索和输入内容最相似的实体
            distances = scipy.spatial.distance.cdist([query_embedding], self.wordlist_embeddings, 'cosine')[0]
            results = zip(range(len(distances)), distances)
            results = sorted(results, key=lambda x: x[1])
            no_entity+="- 和您输入最相似的 {} 个词及匹配度如下：".format(number_top_matches)
            for idx, distance in results[0:number_top_matches]:
                no_entity+=self.wordlist[idx].strip()+"(%.4f)" % (1 - distance)

        if queries:
            question_types.append('no match entity')
        else:
            return {},no_entity
    # 问句中包含哪些类型的实体
    entity_types = []
    for type in ques_word_dict.values():
        entity_types.append(type)

    # 匹配问题类型
    # 单个疾病的信息查询
    # 简介
    if self.ques_type(self.intro_queswords, question) and ('disease' in entity_types):
        question_types.append('disease_intro')
    # 科室
    if self.ques_type(self.dept_queswords, question) and ('disease' in entity_types):
        question_types.append('disease_dept')
    # 病因
    if self.ques_type(self.cause_queswords, question) and ('disease' in entity_types):
        question_types.append('disease_cause')
    # 症状
    if self.ques_type(self.symptom_queswords, question) and ('disease' in entity_types):
        question_types.append('disease_symptom')
    # 检查
    if self.ques_type(self.check_queswords, question) and ('disease' in entity_types):
        question_types.append('disease_check')
    # 药物
    if self.ques_type(self.drug_queswords, question) and ('disease' in entity_types):
        question_types.append('disease_drug')
    # 治疗方法
    if self.ques_type(self.treat_queswords, question) and ('disease' in entity_types):
        question_types.append('disease_treat')
    # 并发症
    if self.ques_type(self.cmp_queswords, question) and ('disease' in entity_types):
        question_types.append('disease_complication')

    # 通过症状推测疾病
    if (self.ques_type(self.disease_queswords, question) or self.ques_type(self.symptom_queswords,
                                                                           question) or self.ques_type(
            self.cause_queswords, question) or self.ques_type(self.treat_queswords, question)) and (
            'symptom' in entity_types):
        question_types.append('symptom_disease')
    # 药品能治疗的疾病
    if self.ques_type(self.cure_queswords, question) and ('drug' in entity_types):
        question_types.append('drug_disease')

    if ('disease' in entity_types) and self.ques_type(self.all_disease_queswords, question) == False:
        question_types.append('disease_others')
    if ('drug' in entity_types) and self.ques_type(self.cure_queswords, question) == False:
        question_types.append('drug_others')
    if ('symptom' in entity_types) and (
            self.ques_type(self.disease_queswords, question) or self.ques_type(self.symptom_queswords,
                                                                               question) or self.ques_type(
            self.cause_queswords, question)) == False:
        question_types.append('symptom_others')

    question_data['question_types'] = question_types
    return question_data,no_entity
```

#### 2.2.3 查询生成（Question_to_Cypher 类）

- **实现原理**：根据问题类型和实体生成对应的 Cypher 查询语句
- **查询类型**：针对不同问题类型生成不同的查询语句
- **关系查询**：处理实体之间的关系，如疾病与症状、疾病与药物等

```python
# 查询生成核心代码 - 位于 webnew/medicine/searchqa/question_cypher.py:45-96
def match_cypher(self, entity_list, question_type):
    if not entity_list:
        return []
    match = []

    # 简介
    if question_type == 'disease_intro':
        match = ["MATCH (n:Disease) where n.name = '{}' return n.name, n.introduction".format(i) for i in entity_list]
    # 科室（关系）
    elif question_type == 'disease_dept':
        match = ["MATCH (n:Disease)-[r:DEPARTMENT_IS]-(m:Department) where n.name = '{}' return n.name, m.name".format(i) for i in entity_list]
    # 症状（关系）
    elif question_type == 'disease_symptom':
        match = ["MATCH (n:Disease)-[r:HAS_SYMPTOM]-(m:Symptom) where n.name = '{}' return n.name, m.name".format(i) for i in entity_list]
    # 检查
    elif question_type == 'disease_check':
        match = ["MATCH (n:Disease) where n.name = '{}' return n.name, n.inspect".format(i) for i in entity_list]
    # 药物（关系）
    elif question_type == 'disease_drug':
        match = ["MATCH (n:Disease)-[r:HAS_DRUG]-(m:Drug) where n.name = '{}' return n.name, m.name".format(i) for i in entity_list]
    # 治疗方法
    elif question_type == 'disease_treat':
        match = ["MATCH (n:Disease) where n.name = '{}' return n.name, n.treatment".format(i) for i in entity_list]
    # 并发症（关系）
    elif question_type == 'disease_complication':
        match_1 = ["MATCH (n:Disease)-[r:HAS_COMPLICATION]-(m:Disease) where n.name = '{}' return n.name, m.name".format(i) for i in entity_list]
        match_2 = ["MATCH (m:Disease)-[r:HAS_COMPLICATION]-(n:Disease) where n.name = '{}' return n.name, m.name".format(i) for i in entity_list]
        match = match_1 + match_2
    # 已知症状查疾病
    elif question_type == 'symptom_disease':
        match = ["MATCH (n:Disease)-[r:HAS_SYMPTOM]-(m:Symptom) where m.name = '{}' return n.name, m.name limit 25".format(i) for i in entity_list]
    # 已知药品查疾病
    elif question_type == 'drug_disease':
        match = ["MATCH (n:Disease)-[r:HAS_DRUG]-(m:Drug) where m.name = '{}' return n.name, m.name limit 25".format(i) for i in entity_list]

    return match
```

#### 2.2.4 答案生成（Question_Answer 类）

- **实现原理**：执行 Cypher 查询，获取结果并格式化
- **答案格式**：根据问题类型生成不同格式的答案
- **错误处理**：当查询无结果时，提供友好的提示信息

```python
# 答案生成核心代码 - 位于 webnew/medicine/searchqa/question_answer.py:30-109
def form_answer(self, question_type, answer):
    output_answer = []
    if not answer and question_type != 'disease_others' and question_type != 'symptom_others' and question_type != 'drug_others':
        return ''
    # 简介
    if question_type == 'disease_intro':
        form = [i['n.introduction'] for i in answer if i['n.introduction'] != None]
        disease = answer[0]['n.name']
        output_answer = '{0}的简介如下：{1}'.format(disease, '；'.join(list(set(form)))) if form != [] else '没有查询到{0}的简介，请尝试其他问题。'.format(disease)

    # 科室（关系）
    elif question_type == 'disease_dept':
        form = [i['m.name'] for i in answer]
        disease = answer[0]['n.name']
        output_answer = '{0}隶属的科室是：{1}'.format(disease, '；'.join(list(set(form)))) if form != [] else '没有查询到{0}隶属的科室，请尝试其他问题。'.format(disease)

    # 病因
    elif question_type == 'disease_cause':
        form = [i['n.cause'] for i in answer if i['n.cause'] != None]
        disease = answer[0]['n.name']
        output_answer = '{0}可能的病因有：{1}'.format(disease, '；'.join(list(set(form)))) if form != [] else '没有查询到{0}可能的病因，请尝试其他问题。'.format(disease)

    # 症状（关系）
    elif question_type == 'disease_symptom':
        form = [i['m.name'] for i in answer]
        disease = answer[0]['n.name']
        output_answer = '{0}的症状有：{1}'.format(disease, '；'.join(list(set(form)))) if form != [] else '没有查询到{0}的症状，请尝试其他问题。'.format(disease)

    # 检查
    elif question_type == 'disease_check':
        form = [i['n.inspect'] for i in answer if i['n.inspect'] != None]
        disease = answer[0]['n.name']
        output_answer = '检查{0}要做的项目有：{1}'.format(disease, '；'.join(list(set(form)))) if form != [] else '没有查询到{0}的相关检查项目，请尝试其他问题。'.format(disease)

    # 药物（关系）
    elif question_type == 'disease_drug':
        form = [i['m.name'] for i in answer]
        disease = answer[0]['n.name']
        output_answer = '治疗{0}的药物有：{1}'.format(disease, '；'.join(list(set(form)))) if form != [] else '没有查询到能治疗{0}的药物，请尝试其他问题。'.format(disease)

    # 治疗方法
    elif question_type == 'disease_treat':
        form = [i['n.treatment'] for i in answer if i['n.treatment'] != None]
        disease = answer[0]['n.name']
        output_answer = '{0}的治疗方法有：{1}'.format(disease, '；'.join(list(set(form)))) if form != [] else '没有查询到{0}的治疗方法，请尝试其他问题。'.format(disease)

    # 并发症（关系）
    elif question_type == 'disease_complication':
        form = [i['m.name'] for i in answer]
        disease = answer[0]['n.name']
        output_answer = '{0}的并发症有：{1}'.format(disease, '；'.join(list(set(form)))) if form != [] else '没有查询到{0}的并发症，请尝试其他问题。'.format(disease)

    # 已知症状查疾病（关系）
    elif question_type == 'symptom_disease':
        form = [i['n.name'] for i in answer]
        symptom = answer[0]['m.name']
        output_answer = '{0}的症状可能是因为如下疾病：{1}。关于治疗方式，请进一步查询。'.format(symptom, '；'.join(list(set(form)))) if form != [] else '没有查询到{0}可能对应的疾病，请尝试其他问题。'.format(symptom)

    # 已知药品查疾病（关系）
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
```

## 3. 图数据库的可视化

### 3.1 实现方式

- **技术选型**：使用 Neovis.js 库实现图数据库的可视化
- **可视化内容**：展示疾病、症状、药物、科室等实体及其关系
- **交互功能**：
  - 节点点击展开：点击节点时展示其相关的实体和关系
  - 搜索功能：通过关键字搜索相关实体
  - 节点颜色区分：不同类型的节点使用不同的颜色

### 3.2 核心配置

```javascript
// 图数据库可视化配置
var config = {
    containerId: "viz",
    neo4j: {
        serverUrl: "bolt://localhost:7687",
        serverUser: "neo4j",
        serverPassword: "12345678"
    },
    visConfig:{
        nodes:{shape:'dot',},
        edges:{arrows:{to:{enabled:true}}},
    },
    labels: {
        Disease:{
            [NeoVis.NEOVIS_ADVANCED_CONFIG]:{
                static:{color:'#C990C0'}
            },
            label:'name',
            defaultCaption: '<id>',
            caption: "{name}",
            group:'Disease',
            cpyher:{value:"p=MATCH(n)-[*]->() WHERE id(n)= $id RETURN p"},
            function:{title:(node)=>{return viz.nodeToHtml(node,undefined);}},
        },
        // 其他标签配置...
    },
    relationships: {
        HAS_SYMPTOM:{thicknesss:'weight',caption:true,label:'name'},
        // 其他关系配置...
    },
    hierarchical:true,
    initialCypher: "match(n:Disease) return n limit 10",
};
```

## 4. 安全风险分析

### 4.1 主要安全风险

| 风险类型 | 具体表现 | 潜在影响 |
|---------|---------|---------|
| 硬编码凭据 | 在代码中直接硬编码 Neo4j 数据库的用户名和密码 | 凭据泄露，数据库被未授权访问 |
| 输入验证不足 | 缺乏对用户输入的验证和过滤 | 可能导致注入攻击，如 Cypher 注入 |
| 缺乏访问控制 | 没有用户认证和授权机制 | 任何人都可以访问系统，可能导致数据泄露 |
| 数据爬取合规性 | 爬取医疗数据可能涉及法律问题 | 可能违反网站的使用条款或相关法律法规 |
| 语义模型加载 | 加载外部语义模型可能存在安全风险 | 可能引入恶意代码或漏洞 |

### 4.2 代码安全问题

1. **硬编码凭据**：

```python
# 在 question_answer.py:6-9 中
self.graph = Graph(
    "bolt: // localhost:7687",
    auth=("neo4j", "12345678")
)

# 在 views.py:12 中
g = Graph("bolt: // localhost:7687", auth=("neo4j", "12345678"))

# 在 graph.html:76-79 中
neo4j: {
    serverUrl: "bolt://localhost:7687",
    serverUser: "neo4j",
    serverPassword: "12345678"
}
```

2. **输入验证不足**：

```python
# 在 views.py:25-32 中
dtext = request.POST.get("dd","").
nametext = request.POST.get("textd","").
global lasttext
lasttext = nametext if nametext else lasttext
cypher = "MATCH (n)-[r:DEPARTMENT_IS]->(m:Department) where m.name='"+lasttext+"' return n "
if dtext:
    cypher = "MATCH (n:Disease)-[r:DEPARTMENT_IS]->(m:Department) where m.name='" + lasttext + "' and n.name contains '"+dtext+"' return n "
```

3. **缺乏访问控制**：

```python
# 在 views.py:61-75 中
def search(request):
    if request.method == 'POST':
        ybtn = request.POST.get('ybtn','')
        if ybtn!='':
            search_text = request.POST.get('searchtext','')
            question = search_text
            ans = QA(question,match,Cypher,answer)
            # 没有任何访问控制
            if(len(list_A)>4):
                del(list_A[0])
                del(list_Q[0])
            list_A.append(ans)
            list_Q.append(question)
            ziped = zip(list_A,list_Q)
            return render(request,'medicine/search.html',context={"ziped":ziped})
```

## 5. 项目改进建议

### 5.1 安全改进

1. **移除硬编码凭据**：
   - 使用环境变量或配置文件存储数据库凭据
   - 确保配置文件不被提交到版本控制系统

2. **加强输入验证**：
   - 对用户输入进行严格的验证和过滤
   - 使用参数化查询，避免 Cypher 注入

3. **添加访问控制**：
   - 实现用户认证系统
   - 对敏感操作添加权限控制

4. **合规性处理**：
   - 确保数据爬取符合相关法律法规
   - 对爬取的数据进行适当的处理和标注

### 5.2 功能改进

1. **增强实体识别**：
   - 改进实体提取算法，提高识别准确率
   - 增加更多类型的实体，如治疗方法、检查项目等

2. **优化问答逻辑**：
   - 改进问题分类算法，提高分类准确率
   - 增加多轮对话支持，提高用户体验

3. **扩展知识图谱**：
   - 增加更多类型的关系，如疾病与治疗方法的关系
   - 丰富实体属性，提供更详细的信息

4. **性能优化**：
   - 缓存常用查询结果，提高响应速度
   - 优化 Cypher 查询，减少数据库负载

### 5.3 技术改进

1. **模块化设计**：
   - 进一步拆分核心模块，提高代码可维护性
   - 采用依赖注入等设计模式，提高代码灵活性

2. **容器化部署**：
   - 使用 Docker 容器化部署，提高部署效率和一致性
   - 配置 CI/CD 流水线，自动化测试和部署

3. **监控与日志**：
   - 添加系统监控，及时发现和处理问题
   - 实现详细的日志记录，便于故障排查

## 6. 总结

本项目是一个基于 Django 和 Neo4j 的医疗知识问答系统，通过自然语言处理技术实现了医疗相关问题的自动回答。系统架构清晰，核心问答逻辑设计合理，图数据库可视化功能直观易用。

然而，项目存在一些安全风险，如硬编码凭据、输入验证不足等问题，需要在后续开发中加以改进。同时，在功能和技术方面也有很大的提升空间，如增强实体识别、优化问答逻辑、扩展知识图谱等。

总体而言，这是一个有意义的项目，通过将医疗知识与自然语言处理技术相结合，为用户提供了便捷的医疗信息查询服务。随着技术的不断进步和功能的不断完善，该系统有望在医疗健康领域发挥更大的作用。