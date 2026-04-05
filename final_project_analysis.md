# Final Project 分析报告

## 项目概述

该项目是一个医疗知识问答系统，主要功能包括：

1. **知识图谱显示**：展示疾病节点及其关联关系，支持通过关键字查询相关节点
2. **科室检索**：通过科室浏览相关疾病信息，支持关键词搜索
3. **智能问答**：支持用户输入医疗相关问题，系统自动识别问题类型并返回相应答案

项目结构清晰，分为三个主要模块：
- **Scrapy39**：爬虫模块，从医疗网站抓取数据
- **cut_data**：数据处理模块，对抓取的数据进行清洗和整理
- **webnew**：Web应用模块，实现前端展示和后端逻辑

## 问答模块实现逻辑

### 核心组件

问答模块由三个核心类组成，实现了从用户问题到回答的完整流程：

1. **Question_Match**：负责问题分析和实体提取
2. **Question_to_Cypher**：负责生成Neo4j查询语句
3. **Question_Answer**：负责执行查询并格式化回答

### 工作流程

1. **问题接收**：用户在前端输入问题，通过POST请求发送到服务器

2. **实体提取**：
   - 使用AC自动机（Aho-Corasick）从问题中识别疾病、症状、药物等实体
   - 如果没有识别到实体，使用语义相似度模型（SentenceTransformer）查找相似实体

3. **问题类型识别**：
   - 基于疑问词（如"是什么"、"症状"、"治疗方法"等）判断问题类型
   - 支持的问题类型包括：疾病简介、所属科室、病因、症状、检查项目、药物、治疗方法、并发症，以及通过症状查疾病、通过药物查疾病等

4. **生成Cypher查询**：
   - 根据问题类型和提取的实体，生成对应的Neo4j查询语句
   - 例如，查询疾病症状的Cypher语句：`MATCH (n:Disease)-[r:HAS_SYMPTOM]-(m:Symptom) where n.name = '{疾病名}' return n.name, m.name`

5. **执行查询并生成回答**：
   - 执行Cypher查询，获取结果
   - 根据问题类型格式化回答，返回给用户

### 关键代码分析

#### 1. 实体提取（Question_Match.extract_words）

```python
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

该方法使用AC自动机从问题中提取实体，并处理了实体嵌套的情况（如"小儿癫痫"中包含"癫痫"）。

#### 2. 问题类型识别（Question_Match.match）

```python
def match(self, question):
    question_data = {}
    ques_word_dict = self.extract_words(question)
    question_data['word_dict'] = ques_word_dict
    question_types = []
    # 匹配问题类型的逻辑...
    if self.ques_type(self.intro_queswords, question) and ('disease' in entity_types):
        question_types.append('disease_intro')
    # 其他问题类型的匹配...
    question_data['question_types'] = question_types
    return question_data, no_entity
```

该方法根据问题中的实体类型和疑问词，确定问题的具体类型。

#### 3. Cypher查询生成（Question_to_Cypher.transfer）

```python
def transfer(self, question_data):
    # 将提取的实体分类
    if not question_data:
        return []
    word_dict = question_data['word_dict']
    disease_list = []
    symptom_list = []
    drug_list = []
    # 实体分类逻辑...
    # 根据问题类型生成Cypher查询...
    return cyphers
```

该方法根据问题类型和实体，生成对应的Cypher查询语句。

#### 4. 回答生成（Question_Answer.match_answer）

```python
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
```

该方法执行Cypher查询并根据问题类型格式化回答。

## 安全风险分析

### 1. 硬编码的数据库凭证

**风险等级：高**

在`Question_Answer`类和`views.py`中，Neo4j数据库的凭证被硬编码：

```python
self.graph = Graph(
    "bolt: // localhost:7687",
    auth= ("neo4j", "12345678")
)
```

**风险后果**：
- 代码泄露会导致数据库凭证暴露
- 不利于系统部署和维护

**建议**：
- 使用环境变量或配置文件存储数据库凭证
- 定期更换密码

### 2. Cypher注入风险

**风险等级：高**

在`views.py`的`departsearch`函数中，直接拼接用户输入到Cypher查询：

```python
cypher = "MATCH (n)-[r:DEPARTMENT_IS]->(m:Department) where m.name='"+lasttext+"' return n "
if dtext:
    cypher = "MATCH (n:Disease)-[r:DEPARTMENT_IS]->(m:Department) where m.name='" + lasttext + "' and n.name contains '"+dtext+"' return n "
```

**风险后果**：
- 攻击者可能通过输入恶意Cypher语句执行未授权操作
- 可能导致数据库信息泄露或损坏

**建议**：
- 使用参数化查询，避免直接拼接用户输入
- 对用户输入进行严格验证和过滤

### 3. 前端输入验证不足

**风险等级：中**

系统对用户输入的验证不足，特别是在问答模块中，用户可以输入任意内容。

**风险后果**：
- 可能导致XSS攻击
- 可能导致系统处理异常输入时崩溃

**建议**：
- 在前端和后端都添加输入验证
- 对特殊字符进行转义
- 限制输入长度

### 4. 缺乏访问控制

**风险等级：中**

系统没有实现用户认证和授权机制，任何人都可以访问所有功能。

**风险后果**：
- 可能导致系统被滥用
- 缺乏对敏感操作的保护

**建议**：
- 实现用户认证系统
- 为不同功能设置访问权限

### 5. 实体提取的安全问题

**风险等级：低**

在实体提取过程中，系统使用AC自动机匹配实体，可能存在以下问题：

- 恶意输入可能导致AC自动机匹配异常
- 语义相似度模型可能被滥用

**建议**：
- 对输入进行长度限制和格式验证
- 监控异常输入和查询

## 代码优化建议

1. **数据库连接管理**
   - 使用连接池管理数据库连接
   - 实现数据库连接的异常处理

2. **输入验证和过滤**
   - 对所有用户输入进行严格验证
   - 使用参数化查询防止注入攻击

3. **代码结构优化**
   - 分离业务逻辑和数据访问
   - 模块化代码，提高可维护性

4. **性能优化**
   - 缓存常见查询结果
   - 优化Cypher查询，避免全表扫描

5. **错误处理**
   - 实现全面的错误处理机制
   - 对异常情况进行友好提示

## 总结

该项目实现了一个功能完整的医疗知识问答系统，通过知识图谱和自然语言处理技术，为用户提供医疗相关问题的智能回答。系统的核心功能包括知识图谱展示、科室检索和智能问答。

然而，系统存在一些安全风险，主要包括硬编码的数据库凭证、Cypher注入风险、前端输入验证不足和缺乏访问控制等。这些问题需要在后续开发中加以解决，以提高系统的安全性和可靠性。

总体而言，该项目是一个有意义的医疗知识问答系统，通过进一步优化和改进，可以成为一个实用的医疗信息查询工具。