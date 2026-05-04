# -*- coding: utf-8 -*-
"""
数据模型模块
定义数据库表结构对应的ORM模型
"""
from datetime import datetime
from app import db


class User(db.Model):
    """
    用户模型类
    存储系统用户信息，包括管理员和普通用户
    """
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(64), nullable=False)
    real_name = db.Column(db.String(50))
    email = db.Column(db.String(100))
    role = db.Column(db.SmallInteger, default=0)
    status = db.Column(db.SmallInteger, default=1)
    create_time = db.Column(db.DateTime, default=datetime.utcnow)
    update_time = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """
        将用户对象转换为字典
        
        Returns:
            dict: 用户信息字典
        """
        return {
            'id': self.id,
            'username': self.username,
            'real_name': self.real_name,
            'email': self.email,
            'role': self.role,
            'status': self.status,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None
        }


class KnowledgeCategory(db.Model):
    """
    知识库分类模型类
    管理知识库的分类信息
    """
    __tablename__ = 'knowledge_category'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    create_time = db.Column(db.DateTime, default=datetime.utcnow)
    update_time = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """
        将分类对象转换为字典
        
        Returns:
            dict: 分类信息字典
        """
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None
        }


class Document(db.Model):
    """
    文档模型类
    存储上传的文档信息
    """
    __tablename__ = 'documents'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(255), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('knowledge_category.id'))
    file_path = db.Column(db.String(500))
    file_type = db.Column(db.String(50))
    file_size = db.Column(db.BigInteger)
    content = db.Column(db.Text)
    chunk_count = db.Column(db.Integer, default=0)
    status = db.Column(db.SmallInteger, default=0)
    uploader_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    create_time = db.Column(db.DateTime, default=datetime.utcnow)
    update_time = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    category = db.relationship('KnowledgeCategory', backref='documents')
    uploader = db.relationship('User', backref='documents')
    
    def to_dict(self):
        """
        将文档对象转换为字典
        
        Returns:
            dict: 文档信息字典
        """
        return {
            'id': self.id,
            'title': self.title,
            'category_id': self.category_id,
            'category_name': self.category.name if self.category else None,
            'file_type': self.file_type,
            'file_size': self.file_size,
            'chunk_count': self.chunk_count,
            'status': self.status,
            'uploader_name': self.uploader.real_name if self.uploader else None,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None
        }


class ChatHistory(db.Model):
    """
    问答历史模型类
    记录用户的问答历史
    """
    __tablename__ = 'chat_history'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    session_id = db.Column(db.String(64))
    question = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text)
    source_docs = db.Column(db.Text)
    response_time = db.Column(db.Float)
    rating = db.Column(db.SmallInteger)
    create_time = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='chat_histories')
    
    def to_dict(self):
        """
        将问答历史对象转换为字典
        
        Returns:
            dict: 问答历史信息字典
        """
        import json
        sources = []
        if self.source_docs:
            try:
                sources = json.loads(self.source_docs)
            except:
                sources = []
        
        return {
            'id': self.id,
            'user_id': self.user_id,
            'session_id': self.session_id,
            'question': self.question,
            'answer': self.answer,
            'source_docs': sources,
            'response_time': self.response_time,
            'rating': self.rating,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None
        }


class SystemLog(db.Model):
    """
    系统日志模型类
    记录系统操作日志
    """
    __tablename__ = 'system_logs'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    action = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    ip_address = db.Column(db.String(50))
    create_time = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='logs')
    
    def to_dict(self):
        """
        将日志对象转换为字典
        
        Returns:
            dict: 日志信息字典
        """
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.user.username if self.user else None,
            'action': self.action,
            'description': self.description,
            'ip_address': self.ip_address,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None
        }
