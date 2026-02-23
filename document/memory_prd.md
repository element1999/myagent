# Agent Memory System PRD

## 1. 文档信息

| 项目 | 内容 |
|------|------|
| **文档版本** | v1.0 |
| **创建日期** | 2026-02-20 |
| **作者** | AI Agent Team |
| **状态** | Draft |
| **目标实现** | Claude Code / 自研 Agent |

---

## 2. 产品概述

### 2.1 背景
当前 AI Agent 缺乏精细可控的记忆机制，导致：
- 重要信息丢失（如用户偏好、项目规范）
- 上下文膨胀（无关历史干扰当前任务）
- 记忆黑盒（无法人工审计和修正）

### 2.2 目标
构建**分层文件记忆系统**，实现：
- ✅ 短期记忆（工作记忆）- 当前会话上下文
- ✅ 中期记忆（暂存记忆）- 待审核的候选记忆
- ✅ 长期记忆（持久记忆）- 已确认的项目知识
- ✅ 人工可编辑（纯文本文件）
- ✅ 智能流转（自动提取 + 人工确认）

### 2.3 核心原则
1. **透明性**：所有记忆存储为可读文件（Markdown/JSON）
2. **可控性**：长期记忆必须经过显式或半显式确认
3. **渐进性**：记忆随时间沉淀，非全有或全无
4. **上下文感知**：检索时考虑当前项目、任务类型

---

## 3. 系统架构

### 3.1 记忆分层模型

```mermaid
graph TB
    subgraph Working["工作记忆 (Working Memory)"]
        W1[session.md&lt;br/&gt;当前会话记录]
        W2[scratchpad.md&lt;br/&gt;临时草稿]
        W3[context_summary.md&lt;br/&gt;历史摘要]
    end
    
    subgraph Staging["暂存记忆 (Staging Memory)"]
        S1[candidates.json&lt;br/&gt;结构化候选记忆]
        S2[pending_review.md&lt;br/&gt;待审核列表]
    end
    
    subgraph LongTerm["长期记忆 (Long-term Memory)"]
        L1[profile.md&lt;br/&gt;用户画像]
        L2[patterns.md&lt;br/&gt;代码模式]
        L3[decisions.md&lt;br/&gt;关键决策]
        L4[bugs.md&lt;br/&gt;问题方案]
        L5[projects/&lt;br/&gt;项目特定记忆]
    end
    
    Working --&gt;|提取候选| Staging
    Staging --&gt;|人工确认/自动归档| LongTerm
    LongTerm --&gt;|检索| Working

### 3.2 文件目录结构

``` mermaid
sequenceDiagram
    participant User
    participant Agent
    participant WM as Working Memory
    participant SM as Staging Memory
    
    User->>Agent: 输入
    Agent->>WM: 追加到 session.md
    
    Agent->>Agent: 处理请求
    Agent->>WM: 更新 scratchpad.md
    
    Agent->>Agent: 回合结束
    Agent->>Agent: 调用 extract_candidates()
    
    Agent->>SM: 写入 candidates.json
    Agent->>SM: 更新 pending_review.md
    
    alt 置信度 > 0.9 且 显式确认
        Agent->>SM: 状态标记为 auto_archived
    else 触发审核条件
        Agent->>User: 提示审核 pending_review.md
    end
```

#### 提取规则：
- 用户显式指令："记住..." → 立即提取，高置信度 (0.95+)
- 用户纠错："不对，应该是..." → 提取修正，高置信度 (0.9+)
- 重复模式：同一信息出现 3 次+ → 自动提取，中置信度 (0.7-0.85)
- 成功验证：方案运行成功 → 提取为 pattern，中置信度 (0.75+)

### 5.2 记忆审核流程 (Review)
#### 触发条件：
- 候选数量达到 5 条
- 会话结束（用户输入 /exit 或超时）
- 显式指令 /review
- 高置信度候选积累 3 条+
#### 审核方式：
- 交互式（推荐）：Agent 展示候选，用户自然语言回复
- 批量编辑：生成 pending_review.md，用户直接编辑保存
- 自动归档：置信度 > 0.9 + 类别为 preference/pattern 时自动通过

### 5.3 记忆归档流程 (Archival)
``` mermaid
graph TD
    Start([开始归档]) --> Load[加载候选记忆]
    Load --> CheckAction{审核动作}
    
    CheckAction -->|approve| Append[追加到长期记忆文件]
    CheckAction -->|reject| MarkReject[标记为拒绝]
    CheckAction -->|edit| UpdateContent[更新内容]
    UpdateContent --> Append
    
    Append --> UpdateStatus[更新状态为 approved]
    MarkReject --> UpdateStatusReject[更新状态为 rejected]
    
    UpdateStatus --> EndProcess([结束])
    UpdateStatusReject --> EndProcess
```

### 5.4 记忆检索流程 (Retrieval)

``` mermaid
graph TB
    Query[用户查询] --> Working[1. 搜索工作记忆<br/>最近3轮]
    Query --> Project[2. 搜索项目记忆<br/>projects/{id}.md]
    Query --> Category[3. 搜索类别记忆<br/>patterns/decisions等]
    Query --> Profile[4. 搜索用户画像<br/>profile.md]
    
    Working --> Rank[5. 重排序<br/>时间衰减+相关性]
    Project --> Rank
    Category --> Rank
    Profile --> Rank
    
    Rank --> TopK[返回 Top-K<br/>默认5条]
```

## 6. API 设计
### 6.1 MemoryManager 类
``` code
class MemoryManager:
    def __init__(self, root_path: str, project_id: str = None):
        """
        初始化记忆管理器
        Args:
            root_path: memory/ 目录的绝对路径
            project_id: 当前项目标识（可选）
        """
        pass
    
    # ========== 工作记忆操作 ==========
    
    def start_session(self) -> str:
        """开始新会话，创建 session.md"""
        pass
    
    def add_turn(self, user_input: str, assistant_output: str, 
                 tools_used: List[ToolCall] = None):
        """记录一轮对话"""
        pass
    
    def update_scratchpad(self, content: str, mode: str = "append"):
        """更新草稿"""
        pass
    
    def summarize_working_memory(self) -> str:
        """生成上下文摘要"""
        pass
    
    # ========== 记忆提取 ==========
    
    def extract_candidates(self, recent_turns: int = 3) -> List[Candidate]:
        """
        从近期对话中提取候选记忆
        实现：可调用 LLM 或基于规则
        """
        pass
    
    def add_candidate(self, content: str, category: str, 
                     confidence: float, source: dict):
        """手动添加候选记忆"""
        pass
    
    # ========== 审核与归档 ==========
    
    def get_pending_review(self) -> List[Candidate]:
        """获取待审核列表"""
        pass
    
    def review_candidate(self, candidate_id: str, 
                        action: Literal['approve', 'reject', 'edit'],
                        edited_content: str = None):
        """审核候选记忆"""
        pass
    
    def auto_archive(self):
        """自动归档高置信度候选"""
        pass
    
    # ========== 长期记忆 ==========
    
    def search_long_term(self, query: str, category: str = None,
                        project_id: str = None) -> List[Memory]:
        """检索长期记忆"""
        pass
    
    def update_profile(self, key: str, value: str):
        """更新用户画像"""
        pass
    
    def add_pattern(self, name: str, description: str, example: str):
        """添加代码模式"""
        pass
    
    def record_decision(self, title: str, context: str, 
                       decision: str, rationale: str):
        """记录关键决策"""
        pass
    
    # ========== 工具方法 ==========
    
    def get_context_for_llm(self, current_query: str, 
                           max_tokens: int = 2000) -> str:
        """
        为 LLM 调用组装上下文（工作记忆 + 相关长期记忆）
        """
        pass
    
    def export_memory(self, format: str = "json") -> str:
        """导出所有记忆（用于备份/迁移）"""
        pass
```
### 6.2 配置 Schema
``` json
{
  "version": "1.0",
  "working_memory": {
    "max_turns": 20,
    "max_tokens": 8000,
    "auto_summarize": true
  },
  "extraction": {
    "enabled": true,
    "model": "gpt-4o-mini",
    "confidence_thresholds": {
      "auto_archive": 0.9,
      "prompt_review": 0.7,
      "discard": 0.5
    }
  },
  "staging": {
    "max_candidates": 10,
    "review_trigger": {
      "count_threshold": 5,
      "on_session_end": true,
      "on_explicit_command": true
    }
  },
  "retrieval": {
    "max_results": 5,
    "recency_decay": 0.95,
    "category_weights": {
      "preference": 1.2,
      "pattern": 1.1,
      "decision": 1.0,
      "bug": 1.3
    }
  },
  "files": {
    "profile": "long_term/profile.md",
    "patterns": "long_term/patterns.md",
    "decisions": "long_term/decisions.md",
    "bugs": "long_term/bugs.md",
    "projects_dir": "long_term/projects/"
  }
}
```

## 7. 实现指南
### 7.1 技术栈建议
| 组件   | 推荐方案             | 备选方案                 |
| ---- | ---------------- | -------------------- |
| 文件存储 | 本地 Markdown/JSON | SQLite (如果需要查询性能)    |
| 文本搜索 | 简单字符串匹配          | BM25 / Embedding 相似度 |
| 摘要生成 | LLM API          | 本地小模型                |
| 候选提取 | LLM API + 规则     | 纯规则引擎                |

### 7.2 关键实现细节
1. 文件锁机制
``` python
import filelock

def safe_write(filepath, content):
    lock_path = f"{filepath}.lock"
    with filelock.FileLock(lock_path, timeout=10):
        with open(filepath, 'w') as f:
            f.write(content)
```

2. Token 估算
```
def estimate_tokens(text: str) -> int:
    # 简单估算：英文 1 token ≈ 4 chars，中文 1 token ≈ 1.5 chars
    # 或使用 tiktoken 库精确计算
    pass
```

3. 增量更新
使用 aiofiles 进行异步文件操作
大文件（如 session.md）使用追加模式而非重写
定期压缩（如每 100 轮对话归档旧 session）

4. 版本控制友好
在文件头部添加 .gitignore 建议：
<!-- .gitignore 建议 -->
# 工作记忆（无需版本控制）
memory/working/

# 暂存记忆（可选）
memory/staging/candidates.json

# 保留长期记忆
# memory/long_term/

## 8. 测试策略
### 8.1 集成测试场景
完整会话流程：启动 → 对话 10 轮 → 提取候选 → 审核 → 归档 → 检索验证
边界情况：空记忆、超大 session、并发写入
人工干预：直接编辑长期记忆文件，验证系统正确读取
### 8.3 评估指标
提取准确率：候选记忆与人工标注的相关性
归档精确率：自动归档的记忆中正确的比例
检索召回率：相关记忆被成功检索的比例
用户满意度：人工审核时的确认率