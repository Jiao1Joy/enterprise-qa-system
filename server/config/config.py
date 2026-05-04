# -*- coding: utf-8 -*-
"""
应用配置模块
定义数据库连接、JWT密钥、Ollama配置等
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """应用配置类"""
    
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'enterprise-qa-secret-key-2024'
    
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key-2024'
    JWT_EXPIRATION_HOURS = 24
    
    MYSQL_HOST = os.environ.get('MYSQL_HOST') or 'localhost'
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT') or 3306)
    MYSQL_USER = os.environ.get('MYSQL_USER') or 'root'
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD') or '123456'
    MYSQL_DATABASE = os.environ.get('MYSQL_DATABASE') or 'db_enterprise_qa'
    
    SQLALCHEMY_DATABASE_URI = f'mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}?charset=utf8mb4'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False
    
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads')
    ALLOWED_EXTENSIONS = {'txt', 'pdf', 'doc', 'docx', 'md'}
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    
    CHROMA_PERSIST_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'chroma_db')
    
    OLLAMA_BASE_URL = os.environ.get('OLLAMA_BASE_URL') or 'http://localhost:11434'
    LLM_MODEL = os.environ.get('LLM_MODEL') or 'qwen2.5:7b-instruct'
    EMBEDDING_MODEL = os.environ.get('EMBEDDING_MODEL') or 'nomic-embed-text:latest'
    
    CHUNK_SIZE = 500
    CHUNK_OVERLAP = 50
    RETRIEVAL_TOP_K = 3


config = Config()
