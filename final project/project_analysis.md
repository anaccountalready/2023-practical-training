# 医疗知识图谱系统项目分析

## 一、项目内容概述

这是一个基于知识图谱的医疗智能问答系统，主要包含以下几个核心部分：

### 1. 项目结构
```
final project/
├── webnew/                     # Django Web应用
│   ├── medicine/
│   │   ├── searchqa/           # 问答模块核心
│   │   │   ├── question_match.py      # 问题匹配与实体提取
│   │   │   ├── question_cypher.py     # Cypher查询构建
│   │   │   ├── question_answer.py     # 答案生成
│   │   │   ├── data/           # 实体数据文件
│   │   │   └── worddict.txt    # 自定义词典
│   │   ├── models.py           # 知识图谱构建
│   │   ├── views.py            # 视图函数
│   │   └── admin.py
│   └── manage.py
├── Scrapy39/                   # 爬虫模块
│   ├── spiders/
│   │   ├── a39net.py
│   │   └── haodaifu.py
│   └── items.py
└── cut_data/                   # 数据处理
    └── cut_data.py
```

### 2. 主要功能模块

#### (1) 知识图谱可视化
- 首页展示疾病节点知识图谱
- 点击节点显示相关路径信息
- 支持关键字搜索和图谱查询

#### (2) 科室检索
- 左侧导航栏显示所有科室列表
- 点击科室展示该科室下的所有疾病详细信息
- 支持疾病名称搜索过滤

#### (3) 智能问答系统
- 自然语言问题输入
- 支持多种类型的医疗问题查询
- 聊天式交互界面展示回答

---

## 二、问答模块实现逻辑

问答模块是项目的核心功能，采用**规则匹配+知识图谱查询**的方式实现，主要流程如下：

### 1. 初始化与配置 (question_match.py)

```python
# 加载自定义词典
jieba.load_userdict("C:/Users/DELL/Desktop/question_ver2.0/worddict.txt")

# 加载预训练的语义相似度模型
self.model = SentenceTransformer('distiluse-base-multilingual-cased')
self.wordlist_embeddings = self.model.encode(self.wordlist)
```

### 2. 问题处理流程

#### 步骤1：实体提取 (extract_words方法)
- 使用**AC自动机**快速匹配问句中的实体
- 支持疾病、症状、药品三类实体
- 处理实体重叠问题（如"肺炎"和"肺炎链球菌"）

```python
# 构建AC自动机
self.actree = ahocorasick.Automaton()
for index, word in enumerate(self.wordlist):
    self.actree.add_word(word, (index, word))
self.actree.make_automaton()
```

#### 步骤2：问题类型识别 (ques_type方法)
根据预定义的疑问词判断问题类型：
- 疾病简介类（'简介', '什么是', '是什么'）
- 科室查询类（'属于', '什么科', '科室'）
- 症状查询类（'症状', '表现', '症候'）
- 药物查询类（'药', '什么药', '用药'）
- 治疗方法类（'怎么治', '方法', '办法'）
- 病因查询类（'为什么', '原因', '病因'）
- 并发症查询类（'并发症', '并发', '一起发生'）
- 反向查询类（通过症状/药物查疾病）

#### 步骤3：相似度匹配（当无精确实体时）
- 使用jieba分词提取关键词
- 使用SentenceTransformer生成词向量
- 计算与所有实体的余弦相似度
- 返回最相似的5个实体

```python
distances = scipy.spatial.distance.cdist([query_embedding], self.wordlist_embeddings, 'cosine')[0]
results = sorted(zip(range(len(distances)), distances), key=lambda x: x[1])
```

### 3. Cypher查询构建 (question_cypher.py)

根据问题类型和提取的实体生成对应的Cypher查询语句：

```python
# 疾病简介查询
if question_type == 'disease_intro':
    match = ["MATCH (n:Disease) where n.name = '{}' return n.name, n.introduction".format(i) for i in entity_list]

# 症状查询（关系查询）
elif question_type == 'disease_symptom':
    match = ["MATCH (n:Disease)-[r:HAS_SYMPTOM]-(m:Symptom) where n.name = '{}' return n.name, m.name".format(i) for i in entity_list]
```

### 4. 答案生成 (question_answer.py)

连接Neo4j数据库执行查询，格式化返回结果：

```python
# 连接数据库
self.graph = Graph("bolt://localhost:7687", auth=("neo4j", "12345678"))

# 执行查询并格式化答案
cursors = self.graph.run(query).data()
formatted_answer = self.form_answer(question_type, answer_data)
```

### 5. Web接口 (views.py)

```python
def search(request):
    if request.method == 'POST':
        search_text = request.POST.get('searchtext', '')
        ans = QA(search_text, match, Cypher, answer)
        # 维护对话历史（最多5轮）
        if len(list_A) > 4:
            del(list_A[0])
            del(list_Q[0])
        list_A.append(ans)
        list_Q.append(search_text)
        return render(request, 'medicine/search.html', context={"ziped": zip(list_A, list_Q)})
```

---

## 三、安全风险分析

### 1. 严重安全漏洞：Cypher注入攻击

**风险描述**：
代码中直接使用字符串拼接构建Cypher查询语句，存在严重的注入漏洞：

```python
# 危险代码示例
match = ["MATCH (n:Disease) where n.name = '{}' return n.name, n.introduction".format(i) for i in entity_list]
```

**攻击场景**：
攻击者可以构造恶意问题，如：
```
什么是肺炎' AND 1=2 UNION MATCH (n) DETACH DELETE n//
```

**影响**：
- 可以执行任意Cypher查询
- 可以删除所有数据
- 可以读取数据库中所有信息

**修复建议**：
使用参数化查询：
```python
# 正确方式
match = ["MATCH (n:Disease) where n.name = $name return n.name, n.introduction", {"name": entity}]
```

### 2. 硬编码数据库密码

**风险描述**：
数据库连接信息硬编码在代码中：

```python
# question_answer.py
self.graph = Graph("bolt://localhost:7687", auth=("neo4j", "12345678"))

# models.py
self.graph = Graph("bolt://localhost:7687", auth=("neo4j", "12345678"))
```

**影响**：
- 密码泄露风险
- 一旦代码泄露，数据库完全暴露
- 多环境部署困难

**修复建议**：
- 使用环境变量存储密码
- 或使用配置文件并添加到.gitignore

### 3. 硬编码文件路径

**风险描述**：
代码中存在硬编码的绝对路径：

```python
# question_match.py
jieba.load_userdict("C:/Users/DELL/Desktop/question_ver2.0/worddict.txt")
```

**影响**：
- 跨环境部署会失败
- 代码移植性差

### 4. 全局变量使用风险

**风险描述**：
在views.py中使用全局变量维护对话历史：

```python
list_Q=[]
list_A=[]
lasttext=""
```

**影响**：
- 多用户访问时会出现数据混乱
- 不同用户的对话历史会混淆

**修复建议**：
使用Django的session机制存储用户对话历史

### 5. 用户输入未充分验证

**风险描述**：
- 对用户输入的长度、内容类型缺乏验证
- 可能导致XSS攻击（虽然模板会自动转义，但最好提前验证）

### 6. 异常处理不足

**风险描述**：
代码中缺乏充分的异常处理，可能导致：
- 数据库连接失败时程序崩溃
- Neo4j查询失败时没有友好的错误提示

---

## 四、代码质量与可维护性分析

### 优点：
1. 模块划分清晰，职责明确
2. 使用了AC自动机等高效算法
3. 结合了规则匹配和语义相似度
4. 有基本的对话历史维护功能

### 改进建议：
1. **修复所有安全漏洞**，特别是Cypher注入
2. **使用配置文件**管理数据库密码、文件路径等
3. **添加异常处理**和错误日志
4. **代码重构**，提取公共方法
5. **添加单元测试**
6. **使用环境变量**区分开发/生产环境
7. **优化算法**，提高大规模数据下的性能

---

## 五、总结

该项目实现了一个功能完整的医疗知识图谱问答系统，技术选型合理，核心算法设计得当。但在安全性方面存在严重问题，特别是Cypher注入漏洞需要立即修复。此外，在代码质量、可维护性和部署性方面也有较大的改进空间。

**修复优先级**：
1. 🔴 修复Cypher注入漏洞（最高优先级）
2. 🔴 移除硬编码密码
3. 🟠 修复全局变量问题
4. 🟠 添加异常处理
5. 🟡 优化文件路径处理
6. 🟡 代码质量改进
