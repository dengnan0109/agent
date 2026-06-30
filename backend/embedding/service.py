"""嵌入式服务模块

为文本生成两类向量：
- 稠密向量：轻量 TF-IDF 向量 + 本地模拟（无需下载大模型）
- 稀疏向量：基于 BM25 算法的关键词权重向量

如需更高精度，可安装 sentence-transformers 后设 LOCAL_EMBEDDING_MODEL
"""
import os
import math
import httpx
import re
import hashlib
from collections import Counter
from dotenv import load_dotenv

load_dotenv()

# 本地模型全局单例
_local_model = None
_local_dim = None

# TF-IDF 轻量模拟维度
TFIDF_DIM = int(os.getenv("TFIDF_VECTOR_DIM", "384"))


def _get_local_model():
    """尝试加载 sentence-transformers，失败则使用 TF-IDF 轻量方案"""
    global _local_model, _local_dim
    if _local_model is not None:
        return _local_model, _local_dim

    # 优先尝试 sentence-transformers
    model_name = os.getenv("LOCAL_EMBEDDING_MODEL", "")
    if model_name:
        try:
            from sentence_transformers import SentenceTransformer
            print(f"[EMBED] 正在加载本地 Embedding 模型: {model_name} ...")
            _local_model = SentenceTransformer(model_name)
            _local_dim = _local_model.get_sentence_embedding_dimension()
            print(f"[EMBED] 模型加载完成，向量维度: {_local_dim}")
            return _local_model, _local_dim
        except Exception as e:
            print(f"[EMBED] 模型加载失败: {e}，降级为 TF-IDF 模式")

    # 降级：使用轻量 TF-IDF 模拟
    _local_model = "tfidf"
    _local_dim = TFIDF_DIM
    print(f"[EMBED] 使用轻量 TF-IDF 模式，向量维度: {_local_dim}")
    return _local_model, _local_dim


def _hash_to_vector(text: str, dim: int) -> list[float]:
    """用哈希将文本映射为固定维度向量（纯 Python，零依赖）"""
    import numpy as np
    # 将文本切分 n-gram
    chunks = [text[i:i+3] for i in range(0, min(len(text), 500), 3)]
    vec = np.zeros(dim, dtype=np.float32)
    for i, chunk in enumerate(chunks):
        h = int(hashlib.md5(chunk.encode()).hexdigest()[:8], 16)
        idx = h % dim
        vec[idx] += 1.0
    # 归一化
    norm = np.linalg.norm(vec)
    if norm > 0:
        vec = vec / norm
    return vec.tolist()


class EmbeddingService:
    def __init__(self):
        self.api_key = os.getenv("ARK_API_KEY")
        self.base_url = os.getenv("EMBEDDING_BASE_URL", "")
        self.model = os.getenv("EMBEDDER", "text-embedding-v1")
        # 是否使用 dashscope 原生 API
        self.use_dashscope = bool(
            self.base_url and "dashscope" in self.base_url and self.api_key
        )

        # BM25 稀疏向量参数
        self.k1 = 1.5
        self.b = 0.75
        self.doc_freq = Counter()
        self.total_docs = 0
        self.avg_doc_len = 0
        self.vocab = {}

    def fit_corpus(self, texts: list[str]):
        """拟合语料库，计算IDF所需统计量（给BM25用）"""
        doc_lengths = []
        self.doc_freq.clear()
        self.total_docs = len(texts)

        for text in texts:
            tokens = self.tokenize(text)
            doc_lengths.append(len(tokens))
            unique_tokens = set(tokens)
            for t in unique_tokens:
                self.doc_freq[t] += 1

        self.avg_doc_len = sum(doc_lengths) / len(doc_lengths) if doc_lengths else 0

    def tokenize(self, text: str) -> list[str]:
        """简单分词：中文单字 + 英文单词"""
        text = text.lower()
        tokens = []
        ch_pattern = re.compile(r"[一-鿿]")
        en_pattern = re.compile(r"[a-zA-Z]+")

        i = 0
        while i < len(text):
            c = text[i]
            if ch_pattern.match(c):
                tokens.append(c)
                i += 1
            elif en_pattern.match(c):
                match = en_pattern.match(text[i:])
                if match:
                    tokens.append(match.group())
                    i += len(match.group())
            else:
                i += 1
        return tokens

    def get_vector_dim(self) -> int:
        """返回当前使用的稠密向量维度"""
        if self.use_dashscope:
            return int(os.getenv("MILVUS_VECTOR_DIM", "1536"))
        _, dim = _get_local_model()
        return dim

    def get_embeddings(self, texts: list[str]) -> list[list[float]]:
        """生成稠密向量"""
        if self.use_dashscope:
            return self._get_embeddings_dashscope(texts)
        return self._get_embeddings_local(texts)

    def _get_embeddings_local(self, texts: list[str]) -> list[list[float]]:
        """使用本地模型或 TF-IDF 轻量方案生成向量"""
        model, dim = _get_local_model()
        if model == "tfidf":
            return [_hash_to_vector(t, dim) for t in texts]
        # sentence-transformers 路径
        embeddings = model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
        return [emb.tolist() for emb in embeddings]

    def _get_embeddings_dashscope(self, texts: list[str]) -> list[list[float]]:
        """调用 dashscope 生成稠密向量（含重试机制）"""
        import time

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": self.model,
            "input": {"texts": texts},
            "parameters": {"text_type": "document"}
        }

        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = httpx.post(self.base_url, headers=headers, json=data, timeout=60)
                response.raise_for_status()
                result = response.json()
                return [item["embedding"] for item in result["output"]["embeddings"]]
            except Exception as e:
                if attempt < max_retries - 1:
                    time.sleep(2 * (attempt + 1))
                    continue
                raise

    def get_sparse_embedding(self, text: str) -> dict[int, float]:
        """生成单条稀疏向量（BM25）"""
        tokens = self.tokenize(text)
        doc_len = len(tokens)
        tf = Counter(tokens)
        sparse_vec = {}

        for token, freq in tf.items():
            df = self.doc_freq.get(token, 0)
            idf = math.log((self.total_docs - df + 0.5) / (df + 0.5) + 1.0)
            numerator = freq * (self.k1 + 1)
            denominator = freq + self.k1 * (1 - self.b + self.b * doc_len / (self.avg_doc_len or 1))
            score = idf * (numerator / denominator)
            if score > 0:
                if token not in self.vocab:
                    self.vocab[token] = len(self.vocab)
                sparse_vec[self.vocab[token]] = score
        return sparse_vec

    def get_sparse_embeddings(self, texts: list[str]) -> list[dict[int, float]]:
        """批量生成稀疏向量"""
        return [self.get_sparse_embedding(t) for t in texts]
