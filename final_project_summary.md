# Final Project 项目总结报告

## 一、项目内容概括

这是一个**基于知识图谱的医疗问答系统**，主要功能包括：

1. **知识图谱可视化**
   - 首页显示10个疾病节点
   - 点击节点显示相关路径（10条）
   - 支持关键字搜索节点

2. **科室检索**
   - 显示所有科室列表
   - 点击科室显示该科室下的所有疾病信息
   - 支持疾病名称关键字搜索

3. **智能问答**
   - 自然语言问题输入
   - 聊天式结果呈现
   - 支持疾病、症状、药物相关问答
   - 未精确匹配时提供相似建议

### 项目结构
```
final project/
├── Scrapy39/          # 爬虫模块，爬取医疗数据
├── cut_data/          # 数据处理模块
└── webnew/            # Web应用（Django）
    └── medicine/
        └── searchqa/  # 问答模块核心代码
```

---

## 二、问答模块实现逻辑

### 核心文件
- `question_match.py` - 实体提取与问题分类
- `question_cypher.py` - Cypher查询生成
- `question_answer.py` - 答案生成与格式化

### 处理流程

```
用户输入问题
    ↓
question_match.py: 实体提取与问题类型分类
    ├─ AC自动机提取实体（疾病/症状/药物）
    ├─ jieba分词进行词性标注
    ├─ SentenceTransformer计算语义相似度
    └─ 根据疑问词分类问题类型
    ↓
question_cypher.py: 生成Cypher查询语句
    └─ 根据问题类型和实体构建Cypher查询
    ↓
question_answer.py: 执行查询并生成答案
    ├─ 执行Neo4j查询
    └─ 格式化结果为自然语言回答
    ↓
返回用户答案
```

### 支持的问题类型

| 问题类型 | 说明 |
|---------|------|
| disease_intro | 疾病简介 |
| disease_dept | 疾病所属科室 |
| disease_cause | 疾病病因 |
| disease_symptom | 疾病症状 |
| disease_check | 疾病检查项目 |
| disease_drug | 治疗疾病的药物 |
| disease_treat | 疾病治疗方法 |
| disease_complication | 疾病并发症 |
| symptom_disease | 根据症状查疾病 |
| drug_disease | 根据药物查可治疗疾病 |

---

## 三、代码安全风险分析

### 3.1 严重安全风险

#### 1. **Cypher注入漏洞**
**位置**：`medicine/searchqa/question_cypher.py:51-94`

**问题代码**：
```python
match = ["MATCH (n:Disease) where n.name = '{}' return n.name, n.introduction".format(i) for i in entity_list]
```

**风险**：直接字符串格式化构建查询，存在注入风险。如输入`感冒' OR '1'='1`可篡改查询。

**修复建议**：使用参数化查询
```python
self.graph.run("MATCH (n:Disease) where n.name = $name return n.name, n.introduction", name=i)
```

---

#### 2. **硬编码敏感信息**
**位置**：
- `medicine/searchqa/question_answer.py:6-9`
- `medicine/views.py:12`
- `medicine/models.py:11`

**问题代码**：
```python
self.graph = Graph("bolt://localhost:7687", auth=("neo4j", "12345678"))
```

**风险**：代码泄露会导致数据库访问权限丢失。

**修复建议**：使用环境变量或`.env`文件管理配置。

---

#### 3. **CSRF保护被禁用**
**位置**：`webnew/settings.py:47`

**问题**：`#'django.middleware.csrf.CsrfViewMiddleware',`

**风险**：易受跨站请求伪造攻击。

**修复建议**：启用CSRF中间件，在表单中使用`{% csrf_token %}`。

---

#### 4. **SECRET_KEY硬编码**
**位置**：`webnew/settings.py:23`

**问题**：
```python
SECRET_KEY = 'django-insecure-bu*6xp4f7!dhqcv@&jhs+r2xfnra=c23(do#y2!9=o=tm6t3s('
```

**风险**：代码泄露会导致会话安全问题。

**修复建议**：从环境变量读取SECRET_KEY。

---

### 3.2 中等安全风险

#### 5. **全局变量并发问题**
**位置**：`medicine/views.py:6-11`

**问题代码**：
```python
list_Q=[]
list_A=[]
lasttext=""
match = Question_Match()
Cypher = Question_to_Cypher()
answer = Question_Answer()
```

**风险**：多用户访问时数据混乱，用户A的问题可能出现在用户B的聊天记录中。

**修复建议**：使用Django会话（session）存储用户特定数据。

---

#### 6. **X-Frame-Options保护被禁用**
**位置**：`webnew/settings.py:50`

**问题**：`#'django.middleware.clickjacking.XFrameOptionsMiddleware',`

**风险**：易受点击劫持攻击。

**修复建议**：启用中间件，配置`X_FRAME_OPTIONS = 'DENY'`。

---

#### 7. **DEBUG模式在生产环境开启**
**位置**：`webnew/settings.py:26`

**问题**：`DEBUG = True`

**风险**：错误页面泄露敏感信息（代码路径、环境变量等）。

**修复建议**：生产环境设置`DEBUG = False`。

---

#### 8. **硬编码文件路径**
**位置**：`medicine/searchqa/question_match.py:13`

**问题代码**：
```python
jieba.load_userdict("C:/Users/DELL/Desktop/question_ver2.0/worddict.txt")
```

**风险**：部署不便，可移植性差。

**修复建议**：使用相对路径或基于项目根目录的路径。

---

### 3.3 一般安全风险

#### 9. **输入验证不足**
**位置**：`medicine/views.py:66-68`

**问题代码**：
```python
search_text = request.POST.get('searchtext','')
question = search_text
ans = QA(question,match,Cypher,answer)
```

**风险**：可能受到XSS攻击，恶意输入可能导致服务异常。

**修复建议**：对用户输入进行长度限制和特殊字符过滤。

---

#### 10. **ALLOWED_HOSTS为空**
**位置**：`webnew/settings.py:28`

**问题**：`ALLOWED_HOSTS = []`

**风险**：生产环境配置不当会导致服务不可用，可能受到Host头攻击。

**修复建议**：明确配置允许的主机名。

---

#### 11. **异常处理不完善**
**位置**：多个文件

**问题**：缺少异常处理机制，数据库查询失败可能导致服务崩溃。

**修复建议**：添加try-except异常捕获，实现合理的错误处理和降级机制。

---

## 四、安全修复优先级

| 优先级 | 问题 | 影响 | 修复难度 |
|-------|------|------|---------|
| 🔴 高 | Cypher注入 | 数据库数据泄露/篡改 | 中 |
| 🔴 高 | 硬编码数据库密码 | 数据库未授权访问 | 低 |
| 🔴 高 | CSRF保护被禁用 | 跨站请求伪造攻击 | 低 |
| 🔴 高 | SECRET_KEY硬编码 | 会话安全问题 | 低 |
| 🟠 中 | 全局变量并发问题 | 用户数据泄露 | 中 |
| 🟠 中 | X-Frame-Options禁用 | 点击劫持攻击 | 低 |
| 🟠 中 | DEBUG模式开启 | 敏感信息泄露 | 低 |
| 🟠 中 | 硬编码文件路径 | 部署问题 | 低 |
| 🟡 低 | 输入验证不足 | XSS攻击 | 低 |
| 🟡 低 | ALLOWED_HOSTS为空 | Host头攻击 | 低 |
| 🟡 低 | 异常处理不完善 | 服务稳定性 | 中 |

---

## 五、总结

### 项目优点
1. 架构清晰，模块划分合理
2. 实现了完整的知识图谱问答流程
3. 支持多种医疗相关问题类型
4. 使用了合适的技术栈（Neo4j+Django）

### 主要安全问题
1. **Cypher注入**是最严重的安全风险，必须优先修复
2. **硬编码敏感信息**（数据库密码、SECRET_KEY）是高危问题
3. **CSRF保护被禁用**是严重的安全隐患
4. **Django安全中间件被禁用**（XFrameOptionsMiddleware）
5. **DEBUG模式在生产环境开启**会泄露敏感信息
6. **全局变量使用**在Web应用中存在并发风险

### 改进建议
1. 立即修复Cypher注入漏洞，使用参数化查询
2. 将所有敏感配置移到环境变量或配置文件（.env）
3. 启用Django的CSRF保护和XFrameOptions中间件
4. 生产环境关闭DEBUG模式，配置ALLOWED_HOSTS
5. 重构全局变量为Django会话（session）存储
6. 添加输入验证和异常处理机制
7. 进行安全审计和渗透测试
8. 使用HTTPS加密传输

---

**报告生成时间**：2026-03-28
**分析范围**：final project 项目的问答模块