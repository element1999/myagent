# 向量数据库搜索工具
from typing import Dict, Any, List
from tools.base_tool import BaseTool
import os
import json
import time
import numpy as np
from fastembed import TextEmbedding


class VectorSearchTool(BaseTool):
    """向量数据库搜索工具"""
    
    def __init__(self):
        super().__init__()
        self.description = "向量数据库搜索"
        self.vector_db_path = os.path.join(os.path.dirname(__file__), "..", "vector_db")
        self.model_path = os.path.join(self.vector_db_path, "model")
        self.index_path = os.path.join(self.vector_db_path, "index.json")
        self.embeddings_path = os.path.join(self.vector_db_path, "embeddings.npy")
        
        # 确保目录存在
        os.makedirs(self.vector_db_path, exist_ok=True)
        
        # 加载或初始化模型
        try:
            self.model = TextEmbedding('BAAI/bge-small-zh-v1.5')
        except Exception as e:
            print(f"加载模型失败，使用默认模型: {e}")
            self.model = TextEmbedding('BAAI/bge-small-en-v1.5')
        
        # 加载或初始化索引
        self._load_index()
    
    def _load_index(self):
        """加载索引和嵌入"""
        if os.path.exists(self.index_path):
            with open(self.index_path, 'r', encoding='utf-8') as f:
                self.index = json.load(f)
        else:
            self.index = []
        
        if os.path.exists(self.embeddings_path):
            self.embeddings = np.load(self.embeddings_path)
        else:
            self.embeddings = np.array([])
    
    def _save_index(self):
        """保存索引和嵌入"""
        with open(self.index_path, 'w', encoding='utf-8') as f:
            json.dump(self.index, f, ensure_ascii=False, indent=2)
        
        if len(self.embeddings) > 0:
            np.save(self.embeddings_path, self.embeddings)
    
    def _calculate_embedding(self, text: str) -> np.ndarray:
        """计算文本嵌入"""
        embeddings = list(self.model.embed([text]))
        return np.array(embeddings[0])
    
    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """计算余弦相似度"""
        return np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))
    
    def run(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """执行向量搜索
        
        Args:
            params: 包含以下参数
                query: 搜索查询
                k: 返回结果数量 (可选，默认为5)
                threshold: 相似度阈值 (可选，默认为0.5)
        
        Returns:
            包含搜索结果的字典
        """
        try:
            query = params.get('query')
            if not query:
                return {"error": "搜索查询不能为空"}
            
            k = params.get('k', 5)
            threshold = params.get('threshold', 0.5)
            
            # 计算查询嵌入
            query_embedding = self._calculate_embedding(query)
            
            # 执行搜索
            results = []
            if len(self.embeddings) > 0:
                # 计算所有文档的相似度
                similarities = []
                for i, doc in enumerate(self.index):
                    doc_embedding = self.embeddings[i]
                    similarity = self._cosine_similarity(query_embedding, doc_embedding)
                    if similarity >= threshold:
                        similarities.append((similarity, doc))
                
                # 按相似度排序并返回前k个结果
                similarities.sort(key=lambda x: x[0], reverse=True)
                for similarity, doc in similarities[:k]:
                    results.append({
                        "content": doc.get('content', ''),
                        "similarity": float(similarity),
                        "timestamp": doc.get('timestamp', 0),
                        "tags": doc.get('tags', [])
                    })
            
            return {
                "success": True,
                "message": "向量搜索成功",
                "query": query,
                "results": results,
                "total_results": len(results)
            }
        except Exception as e:
            return {"error": f"向量搜索失败: {str(e)}"}
    
    def add_document(self, content: str, tags: List[str] = None):
        """添加文档到向量数据库
        
        Args:
            content: 文档内容
            tags: 文档标签
        """
        try:
            # 计算嵌入
            embedding = self._calculate_embedding(content)
            
            # 创建文档
            doc = {
                "content": content,
                "timestamp": time.time(),
                "tags": tags or []
            }
            
            # 添加到索引
            self.index.append(doc)
            
            # 添加到嵌入
            if len(self.embeddings) == 0:
                self.embeddings = np.array([embedding])
            else:
                self.embeddings = np.vstack([self.embeddings, embedding])
            
            # 保存索引
            self._save_index()
            
            return True
        except Exception as e:
            print(f"添加文档失败: {e}")
            return False
    
    def get_info(self) -> Dict[str, Any]:
        """获取工具信息"""
        return {
            "name": self.name,
            "description": self.description,
            "params": {
                "query": "搜索查询",
                "k": "返回结果数量 (可选，默认为5)",
                "threshold": "相似度阈值 (可选，默认为0.5)"
            }
        }
    
    def load_documents_from_directory(self, directory: str, file_extensions: List[str] = None):
        """从目录加载文档到向量数据库
        
        Args:
            directory: 目录路径
            file_extensions: 文件扩展名列表，默认为 ['.txt', '.md', '.py']
        
        Returns:
            加载的文档数量
        """
        try:
            if not os.path.exists(directory):
                print(f"目录不存在: {directory}")
                return 0
            
            if not os.path.isdir(directory):
                print(f"不是目录: {directory}")
                return 0
            
            # 默认文件扩展名
            if file_extensions is None:
                file_extensions = ['.txt', '.md', '.py']
            
            loaded_count = 0
            
            # 遍历目录
            for root, dirs, files in os.walk(directory):
                for file in files:
                    # 检查文件扩展名
                    if any(file.endswith(ext) for ext in file_extensions):
                        file_path = os.path.join(root, file)
                        print(f"正在加载文件: {file_path}")
                        
                        try:
                            # 读取文件内容
                            with open(file_path, 'r', encoding='utf-8') as f:
                                content = f.read()
                            
                            # 添加文档
                            tags = ['knowledge', os.path.basename(file)]
                            if self.add_document(content, tags):
                                loaded_count += 1
                                print(f"成功加载文件: {file_path}")
                            else:
                                print(f"加载文件失败: {file_path}")
                        except Exception as e:
                            print(f"读取文件失败 {file_path}: {e}")
            
            print(f"\n加载完成，共加载 {loaded_count} 个文档")
            return loaded_count
        except Exception as e:
            print(f"加载文档失败: {e}")
            return 0
    
    def clear_database(self):
        """清空向量数据库"""
        try:
            self.index = []
            self.embeddings = np.array([])
            self._save_index()
            print("向量数据库已清空")
            return True
        except Exception as e:
            print(f"清空数据库失败: {e}")
            return False
