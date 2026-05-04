# -*- coding: utf-8 -*-
"""
RAG服务模块
实现基于LangChain的检索增强生成功能
包括文档处理、向量存储、问答检索等
"""
import os
import time
import json
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings, OllamaLLM
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from config.config import config


class RAGService:
    """
    RAG服务类
    封装文档处理、向量存储和问答功能
    """
    
    _instance = None
    _vectorstore = None
    _llm = None
    _embeddings = None
    
    def __new__(cls):
        """
        单例模式，确保只有一个RAG服务实例
        
        Returns:
            RAGService: RAG服务实例
        """
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """
        初始化RAG服务
        配置嵌入模型、LLM和向量存储
        """
        if self._vectorstore is None:
            self._embeddings = OllamaEmbeddings(
                base_url=config.OLLAMA_BASE_URL,
                model=config.EMBEDDING_MODEL
            )
            
            self._llm = OllamaLLM(
                base_url=config.OLLAMA_BASE_URL,
                model=config.LLM_MODEL
            )
            
            self.text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=config.CHUNK_SIZE,
                chunk_overlap=config.CHUNK_OVERLAP,
                separators=['\n\n', '\n', '。', '！', '？', '；', '，', ' ', '']
            )
            
            self._init_vectorstore()
    
    def _init_vectorstore(self):
        """
        初始化向量存储
        如果存在持久化的向量数据则加载，否则创建新的
        """
        persist_dir = config.CHROMA_PERSIST_DIR
        if not os.path.exists(persist_dir):
            os.makedirs(persist_dir)
        
        try:
            self._vectorstore = Chroma(
                persist_directory=persist_dir,
                embedding_function=self._embeddings
            )
        except Exception as e:
            print(f"初始化向量存储失败: {e}")
            self._vectorstore = Chroma.from_texts(
                ['初始化文档'],
                self._embeddings,
                persist_directory=persist_dir
            )
    
    def add_document(self, doc_id, title, content, category=None):
        """
        添加文档到向量存储
        
        Args:
            doc_id: 文档ID
            title: 文档标题
            content: 文档内容
            category: 文档分类
            
        Returns:
            int: 生成的文档块数量
        """
        chunks = self.text_splitter.split_text(content)
        
        metadatas = []
        for i, chunk in enumerate(chunks):
            metadata = {
                'doc_id': str(doc_id),
                'title': title,
                'category': category or '未分类',
                'chunk_index': i
            }
            metadatas.append(metadata)
        
        self._vectorstore.add_texts(chunks, metadatas=metadatas)
        
        return len(chunks)
    
    def remove_document(self, doc_id):
        """
        从向量存储中删除文档
        
        Args:
            doc_id: 文档ID
        """
        try:
            self._vectorstore._collection.delete(
                where={'doc_id': str(doc_id)}
            )
        except Exception as e:
            print(f"删除文档失败: {e}")
    
    def query(self, question, top_k=None):
        """
        执行问答查询
        
        Args:
            question: 用户问题
            top_k: 检索的文档数量
            
        Returns:
            dict: 包含答案和来源文档的结果
        """
        if top_k is None:
            top_k = config.RETRIEVAL_TOP_K
        
        start_time = time.time()
        
        try:
            retriever = self._vectorstore.as_retriever(
                search_kwargs={'k': top_k}
            )
            
            docs = retriever.invoke(question)
            
            context = '\n\n'.join([doc.page_content for doc in docs])
            
            prompt_template = """你是一个企业内部知识库助手。请根据以下参考文档回答用户问题。
如果参考文档中没有相关信息，请诚实地说明无法回答，不要编造答案。

参考文档：
{context}

用户问题：{question}

请给出详细、准确的回答："""
            
            prompt = PromptTemplate.from_template(prompt_template)
            
            chain = (
                {"context": lambda x: context, "question": RunnablePassthrough()}
                | prompt
                | self._llm
                | StrOutputParser()
            )
            
            answer = chain.invoke(question)
            
            source_docs = []
            for doc in docs:
                source_info = {
                    'title': doc.metadata.get('title', '未知'),
                    'category': doc.metadata.get('category', ''),
                    'content': doc.page_content[:200] + '...' if len(doc.page_content) > 200 else doc.page_content
                }
                if source_info['title'] not in [s['title'] for s in source_docs]:
                    source_docs.append(source_info)
            
            response_time = time.time() - start_time
            
            return {
                'answer': answer,
                'source_docs': source_docs,
                'response_time': round(response_time, 2)
            }
        except Exception as e:
            return {
                'answer': f'抱歉，问答服务出现错误：{str(e)}',
                'source_docs': [],
                'response_time': time.time() - start_time
            }
    
    def similarity_search(self, query, top_k=5):
        """
        相似度搜索
        
        Args:
            query: 查询文本
            top_k: 返回结果数量
            
        Returns:
            list: 相似文档列表
        """
        try:
            docs = self._vectorstore.similarity_search(query, k=top_k)
            results = []
            for doc in docs:
                results.append({
                    'content': doc.page_content,
                    'title': doc.metadata.get('title', ''),
                    'category': doc.metadata.get('category', ''),
                    'doc_id': doc.metadata.get('doc_id', '')
                })
            return results
        except Exception as e:
            print(f"相似度搜索失败: {e}")
            return []


rag_service = RAGService()
