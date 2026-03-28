# Final Project 项目分析报告

## 项目概括

### 项目名称
医学知识图谱问答系统

### 项目结构
```
final project/
├── webnew/                          # Django项目目录
│   ├── webnew/                      # 项目配置目录
│   │   ├── settings.py              # Django配置文件
│   │   ├── urls.py                  # URL路由配置
│   │   └── ...
│   └── medicine/                    # 医学知识图谱应用
│       ├── models.py                # 知识图谱构建模型
│       ├── views.py                 # 视图逻辑
│       ├── searchqa/                # 问答模块核心目录
│       │   ├── question_match.py    # 问题匹配模块
│       │   ├── question_cypher.py   # Cypher查询生成模块
│       │   ├── question_answer.py   # 答案生成模块
│       │   └── data/                # 问答系统数据文件
│       ├── templates/               # HTML模板文件
│       │   └── medicine/
│       │       ├── index.html       # 首页
│       │       ├── search.html      # 问答页面
│       │       ├── graph.html       # 图谱展示页面
│       │       └── departsearch.html # 科室查询页面
│       └── static/                  # 静态资源文件
├── Scrapy39/                        # 爬虫项目
└── cut_data/                        # 数据处理目录
```

### 项目概述
这是一个基于Django框架和Neo4j图数据库的医学知识图谱问答系统。系统包含以下核心功能：
1. **医学知识图谱构建**：从CSV文件中提取医学实体（疾病、症状、药品、科室等）及其关系，构建Neo4j图数据库
2. **智能问答系统**：实现自然语言问题理解、实体提取、意图识别、Cypher查询生成和答案返回
3. **科室查询功能**：按科室查询相关疾病信息
4. **图谱可视化**：展示医学知识图谱的可视化界面

---

## 问答模块实现逻辑

### 整体流程
问答模块的实现遵循以下流程：

```mermaid
graph TD
    A[用户输入问题] --> B[问题匹配模块]
    B --> C[实体提取]
    C --> D[意图识别]
    D --> E[生成Cypher查询]
    E --> F[查询Neo4j数据库]
    F --> G[生成自然语言答案]
    G --> H[返回结果]
```

### 核心模块详解

#### 1. 问题匹配模块 (`question_match.py`)

**功能**：负责从自然语言问题中提取医学实体，并识别用户的查询意图。

**主要实现**：
- **AC自动机**：用于高效匹配问题中的医学实体（疾病、症状、药品）
- **语义相似度计算**：使用`SentenceTransformer`模型计算语义相似度，处理实体不匹配的情况
- **疑问词匹配**：通过预定义的疑问词列表识别用户意图类型

**实体类型**：
- 疾病 (disease)
- 症状 (symptom)  
- 药品 (drug)

**意图类型**：
- 疾病简介查询
- 疾病科室查询
- 疾病症状查询
- 疾病检查项目查询
- 疾病治疗方法查询
- 疾病用药查询
- 疾病并发症查询
- 症状反查疾病
- 药品适用疾病查询

#### 2. 查询生成模块 (`question_cypher.py`)

**功能**：根据识别出的实体和意图，生成对应的Neo4j Cypher查询语句。

**核心逻辑**：
- 针对不同的意图类型，生成特定的Cypher查询
- 支持直接属性查询和关系查询
- 示例查询：
  ```cypher
  // 疾病简介查询
  MATCH (n:Disease) where n.name = '感冒' return n.name, n.introduction
  
  // 疾病症状查询
  MATCH (n:Disease)-[r:HAS_SYMPTOM]-(m:Symptom) where n.name = '感冒' return n.name, m.name
  
  // 症状反查疾病
  MATCH (n:Disease)-[r:HAS_SYMPTOM]-(m:Symptom) where m.name = '发烧' return n.name, m.name limit 25
  ```

#### 3. 答案生成模块 (`question_answer.py`)

**功能**：执行Cypher查询并将结果转换为自然语言答案。

**处理流程**：
1. 接收Cypher查询列表
2. 执行每个查询获取数据
3. 根据查询类型格式化结果
4. 组合成自然语言回答

#### 4. 主问答流程 (`views.py`中的`search`视图)

```python
def search(request):
    if request.method == 'POST':
        ybtn = request.POST.get('ybtn','')
        if ybtn!='':
            search_text = request.POST.get('searchtext','')
            question = search_text
            ans = QA(question,match,Cypher,answer)
            # 保存对话历史
            if(len(list_A)>4):
                del(list_A[0])
                del(list_Q[0])
            list_A.append(ans)
            list_Q.append(question)
            ziped = zip(list_A,list_Q)
            return render(request,'medicine/search.html',context={"ziped":ziped})
```

---

## 安全风险分析

### 1. 数据库连接信息硬编码

**风险位置**：
- `models.py` 第11行
- `views.py` 第12行

**问题描述**：
Neo4j数据库的连接地址、用户名和密码直接硬编码在代码中：
```python
self.graph = Graph("bolt: // localhost:7687", auth=("neo4j", "12345678"))
```

**风险等级**：高

**解决方案**：
- 使用环境变量存储敏感信息
- 使用配置文件管理数据库连接参数
- Django项目可以使用`django-environ`库

### 2. SQL注入/Cypher注入风险

**风险位置**：`views.py` 第29-32行

**问题描述**：
直接将用户输入拼接到Cypher查询字符串中，存在Cypher注入风险：
```python
cypher = "MATCH (n)-[r:DEPARTMENT_IS]->(m:Department) where m.name='"+lasttext+"' return n "
```

**风险等级**：高

**解决方案**：
- 使用参数化查询
- 对用户输入进行严格的验证和转义
- 使用py2neo的参数传递功能

### 3. CSRF保护被禁用

**风险位置**：`settings.py` 第47行

**问题描述**：
Django的CSRF保护中间件被注释禁用：
```python
#'django.middleware.csrf.CsrfViewMiddleware',
```

**风险等级**：高

**解决方案**：
- 启用CSRF保护
- 在POST请求中使用CSRF token

### 4. X-Frame-Options保护被禁用

**风险位置**：`settings.py` 第50行

**问题描述**：
点击劫持保护中间件被注释禁用：
```python
#'django.middleware.clickjacking.XFrameOptionsMiddleware',
```

**风险等级**：中

**解决方案**：
- 启用X-Frame-Options保护
- 设置合理的X-Frame-Options策略

### 5. 硬编码的文件路径

**风险位置**：`question_match.py` 第13行

**问题描述**：
jieba分词的用户词典路径硬编码为绝对路径：
```python
jieba.load_userdict("C:/Users/DELL/Desktop/question_ver2.0/worddict.txt")
```

**风险等级**：中

**解决方案**：
- 使用相对路径
- 将路径配置到Django settings中
- 使用项目BASE_DIR构建路径

### 6. 调试模式开启

**风险位置**：`settings.py` 第26行

**问题描述**：
DEBUG模式在生产环境中应该关闭：
```python
DEBUG = True
```

**风险等级**：中

**解决方案**：
- 生产环境中设置DEBUG = False
- 配置ALLOWED_HOSTS

### 7. 未处理的异常

**风险位置**：多处代码

**问题描述**：
部分数据库操作未进行异常处理，可能导致程序崩溃或敏感信息泄露。

**风险等级**：中

**解决方案**：
- 添加try-except块处理数据库异常
- 记录错误日志而不是直接打印到控制台

### 8. 全局变量使用

**风险位置**：`views.py` 第6-9行

**问题描述**：
使用全局变量存储问答历史，在多用户环境下会导致数据混乱。

**风险等级**：中

**解决方案**：
- 使用会话(session)存储用户特定数据
- 或者使用数据库持久化存储对话历史

---

## 总结

该项目实现了一个功能较为完整的医学知识图谱问答系统，核心技术包括：
- Django Web框架
- Neo4j图数据库
- 自然语言处理技术
- AC自动机实体匹配
- 语义相似度计算

系统存在多个安全风险，主要集中在：
1. 敏感信息硬编码
2. 注入风险
3. 安全中间件被禁用
4. 路径配置问题

建议在生产部署前修复这些安全问题，以确保系统的安全性和稳定性。
