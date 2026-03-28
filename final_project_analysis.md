# Final Project 项目分析报告

## 一、项目概述

这是一个基于知识图谱的医疗信息查询系统，主要包含以下三个部分：

1. **数据爬取模块**（Scrapy39）：使用Scrapy框架从医疗网站爬取疾病、症状、药物等医疗数据
2. **数据处理模块**（cut_data）：对爬取的数据进行清洗和处理
3. **Web应用模块**（webnew）：基于Django和Neo4j构建的医疗知识图谱查询系统

### 主要功能
- 首页知识图谱可视化展示
- 科室检索和疾病信息查询
- 智能问答系统（重点分析）

---

## 二、问答模块实现逻辑

### 2.1 整体架构

问答模块主要由三个核心文件组成：
1. `question_match.py`：问题理解与实体提取
2. `question_cypher.py`：问题转换为Cypher查询
3. `question_answer.py`：查询执行与答案生成

### 2.2 详细流程

#### 步骤1：问题匹配与实体提取（question_match.py）

**核心功能：**
- 使用AC自动机（Aho-Corasick）从用户问题中快速匹配疾病、症状、药物实体
- 基于关键词匹配判断问题类型
- 如未匹配到实体，使用语义相似度模型（SentenceTransformer）进行模糊匹配

**关键代码分析：**
```python
# 构建AC自动机用于快速实体匹配
self.actree = ahocorasick.Automaton()
for index, word in enumerate(self.wordlist):
    self.actree.add_word(word, (index, word))
self.actree.make_automaton()

# 使用语义相似度模型进行模糊匹配
self.model = SentenceTransformer('distiluse-base-multilingual-cased')
```

**问题类型分类：**
- 疾病相关：简介、科室、病因、症状、检查、药物、治疗方法、并发症
- 症状相关：通过症状查询疾病
- 药物相关：通过药物查询治疗的疾病

#### 步骤2：查询生成（question_cypher.py）

**核心功能：**
- 根据提取的实体和问题类型，生成对应的Cypher查询语句
- 支持关系查询（如疾病-症状、疾病-药物等）和属性查询

**关键代码分析：**
```python
# 示例：生成疾病症状查询
match = ["MATCH (n:Disease)-[r:HAS_SYMPTOM]-(m:Symptom) where n.name = '{}' return n.name, m.name".format(i) for i in entity_list]
```

#### 步骤3：答案生成（question_answer.py）

**核心功能：**
- 执行Cypher查询
- 根据查询结果和问题类型，格式化生成自然语言回答

---

## 三、安全风险分析

### 3.1 严重安全风险

#### 1. Cypher注入漏洞（高危）

**位置：**
- `question_cypher.py:51-94` - 使用字符串格式化构建Cypher查询
- `views.py:29-31` - 直接拼接用户输入到Cypher查询

**问题代码示例：**
```python
# question_cypher.py:52-53
match = ["MATCH (n:Disease) where n.name = '{}' return n.name, n.introduction".format(i) for i in entity_list]

# views.py:29-31
cypher = "MATCH (n)-[r:DEPARTMENT_IS]->(m:Department) where m.name='"+lasttext+"' return n "
```

**风险描述：**
用户可以通过输入特殊字符构造恶意查询，例如：
```
输入：' OR 1=1 //
可能导致：MATCH (n:Disease) where n.name = '' OR 1=1 //' return n.name, n.introduction
```
这可能导致数据库信息泄露或数据被篡改。

#### 2. 硬编码数据库凭据（中高危）

**位置：**
- `question_answer.py:6-9`
- `views.py:12`

**问题代码示例：**
```python
# question_answer.py:6-9
self.graph = Graph(
    "bolt: // localhost:7687",
    auth=("neo4j", "12345678")
)
```

**风险描述：**
数据库凭据直接硬编码在源代码中，一旦代码泄露，数据库将完全暴露。

### 3.2 中等安全风险

#### 3. 路径硬编码问题

**位置：**
- `question_match.py:13`

**问题代码示例：**
```python
jieba.load_userdict("C:/Users/DELL/Desktop/question_ver2.0/worddict.txt")
```

**风险描述：**
路径硬编码导致代码在不同环境中无法正常运行，且可能暴露开发者的本地目录结构。

#### 4. 全局变量使用不当

**位置：**
- `views.py:6-11` - 全局变量存储问答历史

**问题代码示例：**
```python
list_Q=[]
list_A=[]
lasttext=""
match = Question_Match()
Cypher = Question_to_Cypher()
answer = Question_Answer()
```

**风险描述：**
在Django中使用全局变量存储用户会话数据，可能导致不同用户之间的数据混淆和泄露。

### 3.3 潜在安全风险

#### 5. 输入验证不完整

**位置：**
- `question_match.py:101-193` - 问题匹配逻辑

**风险描述：**
虽然有实体匹配，但没有对用户输入进行充分的过滤和验证，可能导致XSS攻击（如果前端没有适当转义）。

#### 6. 异常处理不足

**位置：**
- 整个问答模块缺少完善的异常处理机制

**风险描述：**
数据库连接失败、查询超时等异常可能导致详细错误信息泄露，给攻击者提供信息。

---

## 四、安全建议

### 4.1 针对Cypher注入
**修复方案：** 使用参数化查询
```python
# 错误做法
cypher = "MATCH (n:Disease) where n.name = '{}' return n.name".format(name)

# 正确做法
cypher = "MATCH (n:Disease) where n.name = $name return n.name"
self.graph.run(cypher, name=name)
```

### 4.2 针对硬编码凭据
**修复方案：** 使用环境变量或配置文件
```python
import os
from dotenv import load_dotenv

load_dotenv()
self.graph = Graph(
    os.getenv("NEO4J_URI"),
    auth=(os.getenv("NEO4J_USER"), os.getenv("NEO4J_PASSWORD"))
)
```

### 4.3 针对路径问题
**修复方案：** 使用相对路径或动态路径
```python
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
jieba.load_userdict(os.path.join(BASE_DIR, "worddict.txt"))
```

### 4.4 针对全局变量
**修复方案：** 使用Django会话
```python
# 错误做法
list_Q.append(question)

# 正确做法
if 'questions' not in request.session:
    request.session['questions'] = []
request.session['questions'].append(question)
request.session.modified = True
```

---

## 五、总结

该医疗知识图谱项目在功能实现上较为完整，问答模块采用了AC自动机+语义相似度的混合方案，在实体匹配和模糊查询方面有一定的技术含量。

然而，项目存在**严重的安全漏洞**，特别是Cypher注入和硬编码凭据问题，在生产环境中使用前必须修复。建议按照上述安全建议进行整改，并增加完善的输入验证和异常处理机制。
