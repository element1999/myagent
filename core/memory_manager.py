# 记忆管理模块
from typing import Dict, Any, List, Optional, Literal
from pydantic import BaseModel, Field, ConfigDict
import time
import json
import os
import re
from datetime import datetime
import filelock


class Candidate(BaseModel):
    """候选记忆"""
    id: str
    content: str
    category: str
    confidence: float
    source: Dict[str, Any]
    created_at: float
    status: str = "pending"
    edited_content: Optional[str] = None


class ToolCall(BaseModel):
    """工具调用记录"""
    name: str
    params: Dict[str, Any]
    result: Optional[Dict[str, Any]] = None


class MemoryConfig(BaseModel):
    """记忆系统配置"""
    model_config = ConfigDict(frozen=True)
    
    version: str = "1.0"
    working_memory: Dict[str, Any] = {
        "max_turns": 20,
        "max_tokens": 8000,
        "auto_summarize": True
    }
    extraction: Dict[str, Any] = {
        "enabled": True,
        "model": "gpt-4o-mini",
        "confidence_thresholds": {
            "auto_archive": 0.9,
            "prompt_review": 0.7,
            "discard": 0.5
        }
    }
    staging: Dict[str, Any] = {
        "max_candidates": 10,
        "review_trigger": {
            "count_threshold": 5,
            "on_session_end": True,
            "on_explicit_command": True
        }
    }
    retrieval: Dict[str, Any] = {
        "max_results": 5,
        "recency_decay": 0.95,
        "category_weights": {
            "preference": 1.2,
            "pattern": 1.1,
            "decision": 1.0,
            "bug": 1.3
        }
    }
    files: Dict[str, str] = {
        "profile": "long_term/profile.md",
        "patterns": "long_term/patterns.md",
        "decisions": "long_term/decisions.md",
        "bugs": "long_term/bugs.md",
        "projects_dir": "long_term/projects/"
    }


class WorkingMemory(BaseModel):
    """工作记忆"""
    root_path: str
    session_file: str
    scratchpad_file: str
    summary_file: str
    project_id: Optional[str] = None
    config: MemoryConfig

    @classmethod
    def create(cls, root_path: str, project_id: Optional[str] = None, config: Optional[MemoryConfig] = None):
        """创建工作记忆实例"""
        if config is None:
            config = MemoryConfig()
        
        instance = cls(
            root_path=root_path,
            session_file=os.path.join(root_path, "working", "session.md"),
            scratchpad_file=os.path.join(root_path, "working", "scratchpad.md"),
            summary_file=os.path.join(root_path, "working", "context_summary.md"),
            project_id=project_id,
            config=config
        )
        
        # 确保目录存在
        os.makedirs(os.path.dirname(instance.session_file), exist_ok=True)
        # 初始化文件
        instance._init_files()
        
        return instance

    def _init_files(self):
        """初始化工作记忆文件"""
        # 初始化session.md
        if not os.path.exists(self.session_file):
            lock_path = f"{self.session_file}.lock"
            with filelock.FileLock(lock_path, timeout=10):
                with open(self.session_file, 'w', encoding='utf-8') as f:
                    f.write(f"# Session Log\n\n<!-- .gitignore 建议 -->\n# 工作记忆（无需版本控制）\n# memory/working/\n\nStart time: {datetime.now().isoformat()}\n\n")

        # 初始化scratchpad.md
        if not os.path.exists(self.scratchpad_file):
            lock_path = f"{self.scratchpad_file}.lock"
            with filelock.FileLock(lock_path, timeout=10):
                with open(self.scratchpad_file, 'w', encoding='utf-8') as f:
                    f.write(f"# Scratchpad\n\n<!-- .gitignore 建议 -->\n# 工作记忆（无需版本控制）\n# memory/working/\n\n临时草稿区域\n\n")

        # 初始化context_summary.md
        if not os.path.exists(self.summary_file):
            lock_path = f"{self.summary_file}.lock"
            with filelock.FileLock(lock_path, timeout=10):
                with open(self.summary_file, 'w', encoding='utf-8') as f:
                    f.write(f"# Context Summary\n\n<!-- .gitignore 建议 -->\n# 工作记忆（无需版本控制）\n# memory/working/\n\n对话历史摘要\n\n")

    def add_turn(self, user_input: str, assistant_output: str, tools_used: Optional[List[ToolCall]] = None):
        """记录一轮对话"""
        lock_path = f"{self.session_file}.lock"
        with filelock.FileLock(lock_path, timeout=10):
            with open(self.session_file, 'a', encoding='utf-8') as f:
                f.write(f"## Turn {datetime.now().isoformat()}\n\n")
                f.write(f"### User\n{user_input}\n\n")
                f.write(f"### Assistant\n{assistant_output}\n\n")
                if tools_used:
                    f.write("### Tools Used\n")
                    for tool in tools_used:
                        f.write(f"- {tool.name}: {json.dumps(tool.params, ensure_ascii=False)}\n")
                    f.write("\n")

    def update_scratchpad(self, content: str, mode: str = "append"):
        """更新草稿"""
        lock_path = f"{self.scratchpad_file}.lock"
        with filelock.FileLock(lock_path, timeout=10):
            if mode == "append":
                with open(self.scratchpad_file, 'a', encoding='utf-8') as f:
                    f.write(f"## {datetime.now().isoformat()}\n\n{content}\n\n")
            else:
                with open(self.scratchpad_file, 'w', encoding='utf-8') as f:
                    f.write(f"# Scratchpad\n\n<!-- .gitignore 建议 -->\n# 工作记忆（无需版本控制）\n# memory/working/\n\n{content}\n\n")

    def summarize_working_memory(self) -> str:
        """生成上下文摘要"""
        # 简单实现：读取最近的对话内容并生成摘要
        try:
            with open(self.session_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 提取最近的几轮对话
            turns = re.split(r'## Turn ', content)[-self.config.working_memory["max_turns"]:]
            recent_content = '\n'.join([f"## Turn {turn}" for turn in turns if turn.strip()])
            
            # 更新摘要文件
            summary = f"# Context Summary\n\n<!-- .gitignore 建议 -->\n# 工作记忆（无需版本控制）\n# memory/working/\n\nLast updated: {datetime.now().isoformat()}\n\n{recent_content[:2000]}..." if len(recent_content) > 2000 else recent_content
            
            # 直接写入文件，使用文件锁
            lock_path = f"{self.summary_file}.lock"
            with filelock.FileLock(lock_path, timeout=10):
                with open(self.summary_file, 'w', encoding='utf-8') as f:
                    f.write(summary)
            
            return summary
        except Exception as e:
            print(f"生成摘要失败: {e}")
            return ""

    def get_recent_turns(self, limit: int = 3) -> str:
        """获取最近的对话轮次"""
        try:
            with open(self.session_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            turns = re.split(r'## Turn ', content)[-limit-1:]
            recent_turns = '\n'.join([f"## Turn {turn}" for turn in turns if turn.strip()])
            return recent_turns
        except Exception as e:
            print(f"获取最近对话失败: {e}")
            return ""

    def clear(self):
        """清空工作记忆"""
        # 备份当前会话
        backup_file = f"{self.session_file}.bak.{int(time.time())}"
        if os.path.exists(self.session_file):
            import shutil
            shutil.copy2(self.session_file, backup_file)
        
        # 重新初始化文件
        self._init_files()


class StagingMemory(BaseModel):
    """暂存记忆"""
    root_path: str
    candidates_file: str
    review_file: str
    config: MemoryConfig

    @classmethod
    def create(cls, root_path: str, config: Optional[MemoryConfig] = None):
        """创建暂存记忆实例"""
        if config is None:
            config = MemoryConfig()
        
        instance = cls(
            root_path=root_path,
            candidates_file=os.path.join(root_path, "staging", "candidates.json"),
            review_file=os.path.join(root_path, "staging", "pending_review.md"),
            config=config
        )
        
        # 确保目录存在
        os.makedirs(os.path.dirname(instance.candidates_file), exist_ok=True)
        # 初始化文件
        instance._init_files()
        
        return instance

    def _init_files(self):
        """初始化暂存记忆文件"""
        # 初始化candidates.json
        if not os.path.exists(self.candidates_file):
            lock_path = f"{self.candidates_file}.lock"
            with filelock.FileLock(lock_path, timeout=10):
                with open(self.candidates_file, 'w', encoding='utf-8') as f:
                    json.dump([], f, ensure_ascii=False, indent=2)

        # 初始化pending_review.md
        if not os.path.exists(self.review_file):
            lock_path = f"{self.review_file}.lock"
            with filelock.FileLock(lock_path, timeout=10):
                with open(self.review_file, 'w', encoding='utf-8') as f:
                    f.write("# Pending Review\n\n<!-- .gitignore 建议 -->\n# 暂存记忆（可选）\n# memory/staging/candidates.json\n\n待审核的候选记忆\n\n")

    def add_candidate(self, content: str, category: str, confidence: float, source: Dict[str, Any]):
        """添加候选记忆"""
        # 读取现有候选
        with open(self.candidates_file, 'r', encoding='utf-8') as f:
            candidates = json.load(f)

        # 检查候选数量限制
        if len(candidates) >= self.config.staging["max_candidates"]:
            # 删除最旧的候选
            candidates = candidates[-self.config.staging["max_candidates"] + 1:]

        # 创建新候选
        candidate = Candidate(
            id=f"candidate_{int(time.time())}_{len(candidates)}",
            content=content,
            category=category,
            confidence=confidence,
            source=source,
            created_at=time.time(),
            status="pending"
        )

        # 添加到候选列表
        candidates.append(candidate.model_dump())

        # 保存候选列表
        lock_path = f"{self.candidates_file}.lock"
        with filelock.FileLock(lock_path, timeout=10):
            with open(self.candidates_file, 'w', encoding='utf-8') as f:
                json.dump(candidates, f, ensure_ascii=False, indent=2)

        # 更新待审核文件
        self._update_review_file()

        return candidate.id

    def _update_review_file(self):
        """更新待审核文件"""
        # 读取候选
        with open(self.candidates_file, 'r', encoding='utf-8') as f:
            candidates = json.load(f)

        # 过滤待审核的候选
        pending_candidates = [c for c in candidates if c['status'] == 'pending']

        # 更新review文件
        lock_path = f"{self.review_file}.lock"
        with filelock.FileLock(lock_path, timeout=10):
            with open(self.review_file, 'w', encoding='utf-8') as f:
                f.write(f"# Pending Review\n\n<!-- .gitignore 建议 -->\n# 暂存记忆（可选）\n# memory/staging/candidates.json\n\nLast updated: {datetime.now().isoformat()}\n\n")
                
                if not pending_candidates:
                    f.write("No pending candidates\n")
                else:
                    for i, candidate in enumerate(pending_candidates, 1):
                        f.write(f"## Candidate {i}: {candidate['id']}\n\n")
                        f.write(f"**Category:** {candidate['category']}\n")
                        f.write(f"**Confidence:** {candidate['confidence']}\n")
                        f.write(f"**Created:** {datetime.fromtimestamp(candidate['created_at']).isoformat()}\n\n")
                        f.write(f"**Content:**\n{candidate['content']}\n\n")
                        f.write(f"**Source:**\n{json.dumps(candidate['source'], ensure_ascii=False, indent=2)}\n\n")
                        f.write("---\n\n")

    def get_pending_review(self) -> List[Candidate]:
        """获取待审核候选"""
        with open(self.candidates_file, 'r', encoding='utf-8') as f:
            candidates = json.load(f)
        
        pending_candidates = [Candidate(**c) for c in candidates if c['status'] == 'pending']
        return pending_candidates

    def review_candidate(self, candidate_id: str, action: Literal['approve', 'reject', 'edit'], edited_content: Optional[str] = None):
        """审核候选记忆"""
        # 读取候选
        with open(self.candidates_file, 'r', encoding='utf-8') as f:
            candidates = json.load(f)

        # 查找并更新候选
        updated = False
        for candidate in candidates:
            if candidate['id'] == candidate_id:
                if action == 'edit' and edited_content:
                    candidate['content'] = edited_content
                    candidate['edited_content'] = edited_content
                candidate['status'] = action
                updated = True
                break

        if updated:
            # 保存更新后的候选列表
            lock_path = f"{self.candidates_file}.lock"
            with filelock.FileLock(lock_path, timeout=10):
                with open(self.candidates_file, 'w', encoding='utf-8') as f:
                    json.dump(candidates, f, ensure_ascii=False, indent=2)
            # 更新待审核文件
            self._update_review_file()
            return True
        return False

    def get_candidate(self, candidate_id: str) -> Optional[Candidate]:
        """获取指定候选"""
        with open(self.candidates_file, 'r', encoding='utf-8') as f:
            candidates = json.load(f)
        
        for candidate in candidates:
            if candidate['id'] == candidate_id:
                return Candidate(**candidate)
        return None


class LongTermMemory(BaseModel):
    """长期记忆"""
    root_path: str
    profile_file: str
    patterns_file: str
    decisions_file: str
    bugs_file: str
    projects_dir: str
    config: MemoryConfig

    @classmethod
    def create(cls, root_path: str, config: Optional[MemoryConfig] = None):
        """创建长期记忆实例"""
        if config is None:
            config = MemoryConfig()
        
        instance = cls(
            root_path=root_path,
            profile_file=os.path.join(root_path, "long_term", "profile.md"),
            patterns_file=os.path.join(root_path, "long_term", "patterns.md"),
            decisions_file=os.path.join(root_path, "long_term", "decisions.md"),
            bugs_file=os.path.join(root_path, "long_term", "bugs.md"),
            projects_dir=os.path.join(root_path, "long_term", "projects"),
            config=config
        )
        
        # 确保目录存在
        os.makedirs(os.path.dirname(instance.profile_file), exist_ok=True)
        os.makedirs(instance.projects_dir, exist_ok=True)
        # 初始化文件
        instance._init_files()
        
        return instance

    def _init_files(self):
        """初始化长期记忆文件"""
        # 初始化profile.md
        if not os.path.exists(self.profile_file):
            lock_path = f"{self.profile_file}.lock"
            with filelock.FileLock(lock_path, timeout=10):
                with open(self.profile_file, 'w', encoding='utf-8') as f:
                    f.write("# User Profile\n\n<!-- .gitignore 建议 -->\n# 保留长期记忆\n# memory/long_term/\n\n用户画像和偏好\n\n")

        # 初始化patterns.md
        if not os.path.exists(self.patterns_file):
            lock_path = f"{self.patterns_file}.lock"
            with filelock.FileLock(lock_path, timeout=10):
                with open(self.patterns_file, 'w', encoding='utf-8') as f:
                    f.write("# Code Patterns\n\n<!-- .gitignore 建议 -->\n# 保留长期记忆\n# memory/long_term/\n\n代码模式和最佳实践\n\n")

        # 初始化decisions.md
        if not os.path.exists(self.decisions_file):
            lock_path = f"{self.decisions_file}.lock"
            with filelock.FileLock(lock_path, timeout=10):
                with open(self.decisions_file, 'w', encoding='utf-8') as f:
                    f.write("# Key Decisions\n\n<!-- .gitignore 建议 -->\n# 保留长期记忆\n# memory/long_term/\n\n关键决策记录\n\n")

        # 初始化bugs.md
        if not os.path.exists(self.bugs_file):
            lock_path = f"{self.bugs_file}.lock"
            with filelock.FileLock(lock_path, timeout=10):
                with open(self.bugs_file, 'w', encoding='utf-8') as f:
                    f.write("# Bug Solutions\n\n<!-- .gitignore 建议 -->\n# 保留长期记忆\n# memory/long_term/\n\n问题和解决方案\n\n")

    def add_to_long_term(self, content: str, category: str, source: Dict[str, Any]):
        """添加到长期记忆"""
        if category == "profile":
            self._add_to_file(self.profile_file, content, "Profile Update")
        elif category == "pattern":
            self._add_to_file(self.patterns_file, content, "Code Pattern")
        elif category == "decision":
            self._add_to_file(self.decisions_file, content, "Key Decision")
        elif category == "bug":
            self._add_to_file(self.bugs_file, content, "Bug Solution")
        elif category.startswith("project_"):
            project_id = category.split("_", 1)[1]
            self._add_to_project(project_id, content, "Project Knowledge")
        else:
            # 默认添加到profile
            self._add_to_file(self.profile_file, content, f"{category.capitalize()} Update")

    def _add_to_file(self, file_path: str, content: str, title: str):
        """添加内容到文件"""
        lock_path = f"{file_path}.lock"
        with filelock.FileLock(lock_path, timeout=10):
            with open(file_path, 'a', encoding='utf-8') as f:
                f.write(f"## {title}\n\nAdded: {datetime.now().isoformat()}\n\n{content}\n\n---\n\n")

    def _add_to_project(self, project_id: str, content: str, title: str):
        """添加内容到项目文件"""
        project_file = os.path.join(self.projects_dir, f"{project_id}.md")
        if not os.path.exists(project_file):
            lock_path = f"{project_file}.lock"
            with filelock.FileLock(lock_path, timeout=10):
                with open(project_file, 'w', encoding='utf-8') as f:
                    f.write(f"# Project: {project_id}\n\n<!-- .gitignore 建议 -->\n# 保留长期记忆\n# memory/long_term/\n\nCreated: {datetime.now().isoformat()}\n\n")
        
        lock_path = f"{project_file}.lock"
        with filelock.FileLock(lock_path, timeout=10):
            with open(project_file, 'a', encoding='utf-8') as f:
                f.write(f"## {title}\n\nAdded: {datetime.now().isoformat()}\n\n{content}\n\n---\n\n")

    def search(self, query: str, category: Optional[str] = None, project_id: Optional[str] = None, limit: int = 5) -> List[Dict[str, Any]]:
        """搜索长期记忆"""
        results = []
        query_lower = query.lower()

        # 搜索profile.md
        if not category or category == "profile":
            results.extend(self._search_file(self.profile_file, query_lower, "profile"))

        # 搜索patterns.md
        if not category or category == "pattern":
            results.extend(self._search_file(self.patterns_file, query_lower, "pattern"))

        # 搜索decisions.md
        if not category or category == "decision":
            results.extend(self._search_file(self.decisions_file, query_lower, "decision"))

        # 搜索bugs.md
        if not category or category == "bug":
            results.extend(self._search_file(self.bugs_file, query_lower, "bug"))

        # 搜索项目文件
        if not category or category.startswith("project_"):
            target_project = project_id or (category.split("_", 1)[1] if category and category.startswith("project_") else None)
            if target_project:
                project_file = os.path.join(self.projects_dir, f"{target_project}.md")
                if os.path.exists(project_file):
                    results.extend(self._search_file(project_file, query_lower, f"project_{target_project}"))
            else:
                # 搜索所有项目文件
                for project_file in os.listdir(self.projects_dir):
                    if project_file.endswith('.md'):
                        project_id = project_file[:-3]
                        file_path = os.path.join(self.projects_dir, project_file)
                        results.extend(self._search_file(file_path, query_lower, f"project_{project_id}"))

        # 按相关性排序并返回前limit个结果
        results.sort(key=lambda x: x['relevance'], reverse=True)
        return results[:limit]

    def _search_file(self, file_path: str, query_lower: str, category: str) -> List[Dict[str, Any]]:
        """搜索单个文件"""
        results = []
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # 计算相关性
            relevance = content.lower().count(query_lower) * 1.0
            
            # 应用类别权重
            if category in self.config.retrieval["category_weights"]:
                relevance *= self.config.retrieval["category_weights"][category]
            
            # 应用时间衰减
            last_modified = os.path.getmtime(file_path)
            time_diff = time.time() - last_modified
            days_diff = time_diff / (24 * 3600)
            recency_score = self.config.retrieval["recency_decay"] ** days_diff
            relevance *= recency_score

            if relevance > 0:
                # 提取包含查询的段落
                paragraphs = content.split('\n\n')
                matching_paragraphs = []
                for para in paragraphs:
                    if query_lower in para.lower():
                        matching_paragraphs.append(para.strip())
                        if len(matching_paragraphs) >= 3:
                            break

                results.append({
                    "content": '\n\n'.join(matching_paragraphs),
                    "category": category,
                    "relevance": relevance,
                    "source": file_path,
                    "last_modified": last_modified
                })
        except Exception as e:
            print(f"搜索文件失败 {file_path}: {e}")
        return results


class MemoryManager:
    """记忆管理器"""
    def __init__(self, root_path: Optional[str] = None, project_id: Optional[str] = None):
        """初始化记忆管理器"""
        # 设置根路径
        if root_path is None:
            root_path = os.path.join(os.path.dirname(__file__), "..", "memory")
        self.root_path = os.path.abspath(root_path)
        self.project_id = project_id
        self.config = MemoryConfig()

        # 初始化各层记忆
        self.working = WorkingMemory.create(self.root_path, project_id, self.config)
        self.staging = StagingMemory.create(self.root_path, self.config)
        self.long_term = LongTermMemory.create(self.root_path, self.config)

    # ========== 工作记忆操作 ==========

    def start_session(self) -> str:
        """开始新会话，创建 session.md"""
        session_id = f"session_{int(time.time())}"
        self.working.clear()
        return session_id

    def add_turn(self, user_input: str, assistant_output: str, tools_used: Optional[List[ToolCall]] = None):
        """记录一轮对话"""
        self.working.add_turn(user_input, assistant_output, tools_used)

    def update_scratchpad(self, content: str, mode: str = "append"):
        """更新草稿"""
        self.working.update_scratchpad(content, mode)

    def summarize_working_memory(self) -> str:
        """生成上下文摘要"""
        return self.working.summarize_working_memory()

    # ========== 记忆提取 ==========

    def extract_candidates(self, recent_turns: int = 3) -> List[Candidate]:
        """
        从近期对话中提取候选记忆
        实现：可调用 LLM 或基于规则
        """
        # 获取最近的对话
        recent_content = self.working.get_recent_turns(recent_turns)
        if not recent_content:
            return []

        # 基于规则的提取
        candidates = []

        # 提取用户显式指令
        if "记住" in recent_content:
            # 提取"记住"后面的内容
            matches = re.findall(r'记住[:：]\s*(.+?)(?:\n|$)', recent_content, re.DOTALL)
            for match in matches:
                content = match.strip()
                if content:
                    candidate_id = self.staging.add_candidate(
                        content=content,
                        category="preference",
                        confidence=0.95,
                        source={"type": "explicit_instruction", "turns": recent_turns}
                    )
                    candidates.append(self.staging.get_candidate(candidate_id))

        # 提取用户纠错
        if "不对" in recent_content or "应该是" in recent_content:
            candidate_id = self.staging.add_candidate(
                content=recent_content,
                category="correction",
                confidence=0.9,
                source={"type": "correction", "turns": recent_turns}
            )
            candidates.append(self.staging.get_candidate(candidate_id))

        # 提取重复模式
        # 简单实现：检查关键词出现次数
        keywords = ["总是", "通常", "一般", "建议", "最佳"]
        for keyword in keywords:
            if recent_content.count(keyword) >= 3:
                candidate_id = self.staging.add_candidate(
                    content=recent_content,
                    category="pattern",
                    confidence=0.8,
                    source={"type": "repeated_pattern", "keyword": keyword, "turns": recent_turns}
                )
                candidates.append(self.staging.get_candidate(candidate_id))

        # 提取成功验证
        if "成功" in recent_content or "完成" in recent_content:
            candidate_id = self.staging.add_candidate(
                content=recent_content,
                category="success",
                confidence=0.75,
                source={"type": "success_verification", "turns": recent_turns}
            )
            candidates.append(self.staging.get_candidate(candidate_id))

        return candidates

    def add_candidate(self, content: str, category: str, confidence: float, source: Dict[str, Any]):
        """手动添加候选记忆"""
        return self.staging.add_candidate(content, category, confidence, source)

    # ========== 审核与归档 ==========

    def get_pending_review(self) -> List[Candidate]:
        """获取待审核列表"""
        return self.staging.get_pending_review()

    def review_candidate(self, candidate_id: str, action: Literal['approve', 'reject', 'edit'], edited_content: str = None):
        """审核候选记忆"""
        # 审核候选
        success = self.staging.review_candidate(candidate_id, action, edited_content)
        
        if success and action == 'approve':
            # 获取候选详情
            candidate = self.staging.get_candidate(candidate_id)
            if candidate:
                # 添加到长期记忆
                content = candidate.edited_content or candidate.content
                self.long_term.add_to_long_term(content, candidate.category, candidate.source)

        return success

    def auto_archive(self):
        """自动归档高置信度候选"""
        pending_candidates = self.staging.get_pending_review()
        archived_count = 0

        for candidate in pending_candidates:
            if candidate.confidence > self.config.extraction["confidence_thresholds"]["auto_archive"]:
                # 自动批准
                self.review_candidate(candidate.id, 'approve')
                archived_count += 1

        return archived_count

    # ========== 长期记忆 ==========

    def search_long_term(self, query: str, category: Optional[str] = None, project_id: Optional[str] = None, limit: int = 5) -> List[Dict[str, Any]]:
        """检索长期记忆"""
        return self.long_term.search(query, category, project_id, limit)

    def update_profile(self, key: str, value: str):
        """更新用户画像"""
        content = f"**{key}:** {value}"
        self.long_term.add_to_long_term(content, "profile", {"type": "profile_update", "key": key})

    def add_pattern(self, name: str, description: str, example: str):
        """添加代码模式"""
        content = f"**Name:** {name}\n\n**Description:** {description}\n\n**Example:**\n```\n{example}\n```"
        self.long_term.add_to_long_term(content, "pattern", {"type": "pattern_add", "name": name})

    def record_decision(self, title: str, context: str, decision: str, rationale: str):
        """记录关键决策"""
        content = f"**Title:** {title}\n\n**Context:** {context}\n\n**Decision:** {decision}\n\n**Rationale:** {rationale}"
        self.long_term.add_to_long_term(content, "decision", {"type": "decision_record", "title": title})

    # ========== 工具方法 ==========

    def get_context_for_llm(self, current_query: str, max_tokens: int = 2000) -> str:
        """
        为 LLM 调用组装上下文（工作记忆 + 相关长期记忆）
        """
        context_parts = []

        # 添加工作记忆摘要
        working_summary = self.working.summarize_working_memory()
        if working_summary:
            context_parts.append("# Working Memory Summary\n\n" + working_summary[:1000])

        # 添加相关长期记忆
        long_term_results = self.long_term.search(current_query, limit=self.config.retrieval["max_results"])
        if long_term_results:
            context_parts.append("# Relevant Long-term Memory\n\n")
            for result in long_term_results:
                context_parts.append(f"## {result['category']}\n\n{result['content'][:500]}...\n")

        # 合并上下文
        context = "\n".join(context_parts)
        
        # 限制token数
        estimated_tokens = self.estimate_tokens(context)
        if estimated_tokens > max_tokens:
            # 截断上下文
            context = context[:max_tokens * 4]

        return context

    def export_memory(self, format: str = "json") -> str:
        """导出所有记忆（用于备份/迁移）"""
        if format == "json":
            export_data = {
                "config": self.config.model_dump(),
                "working_memory": {
                    "session_file": self.working.session_file,
                    "scratchpad_file": self.working.scratchpad_file,
                    "summary_file": self.working.summary_file
                },
                "staging_memory": {
                    "candidates_file": self.staging.candidates_file,
                    "review_file": self.staging.review_file
                },
                "long_term_memory": {
                    "profile_file": self.long_term.profile_file,
                    "patterns_file": self.long_term.patterns_file,
                    "decisions_file": self.long_term.decisions_file,
                    "bugs_file": self.long_term.bugs_file,
                    "projects_dir": self.long_term.projects_dir
                }
            }
            return json.dumps(export_data, ensure_ascii=False, indent=2)
        else:
            return "Export format not supported"

    def estimate_tokens(self, text: str) -> int:
        """
        简单估算：英文 1 token ≈ 4 chars，中文 1 token ≈ 1.5 chars
        或使用 tiktoken 库精确计算
        """
        # 简单估算
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
        other_chars = len(text) - chinese_chars
        estimated_tokens = chinese_chars * 0.7 + other_chars * 0.25
        return int(estimated_tokens)

    def should_trigger_review(self) -> bool:
        """检查是否触发审核"""
        pending_candidates = self.staging.get_pending_review()
        count_threshold = self.config.staging["review_trigger"]["count_threshold"]
        return len(pending_candidates) >= count_threshold

    def end_session(self):
        """结束会话，执行清理和自动归档"""
        # 自动提取候选
        self.extract_candidates()
        # 自动归档高置信度候选
        self.auto_archive()
        # 检查是否需要触发审核
        if self.should_trigger_review():
            print("提示：有新的候选记忆需要审核，请运行 /review 命令查看")
        # 生成最终摘要
        self.summarize_working_memory()
