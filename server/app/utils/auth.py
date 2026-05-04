# -*- coding: utf-8 -*-
"""
认证工具模块
提供JWT令牌生成、验证和密码加密功能
"""
import hashlib
import jwt
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify
from config.config import config


def md5_encrypt(password):
    """
    MD5密码加密
    
    Args:
        password: 原始密码字符串
        
    Returns:
        str: MD5加密后的密码
    """
    return hashlib.md5(password.encode('utf-8')).hexdigest()


def generate_token(user_id, username, role):
    """
    生成JWT令牌
    
    Args:
        user_id: 用户ID
        username: 用户名
        role: 用户角色
        
    Returns:
        str: JWT令牌
    """
    payload = {
        'user_id': user_id,
        'username': username,
        'role': role,
        'exp': datetime.utcnow() + timedelta(hours=config.JWT_EXPIRATION_HOURS),
        'iat': datetime.utcnow()
    }
    token = jwt.encode(payload, config.JWT_SECRET_KEY, algorithm='HS256')
    return token


def decode_token(token):
    """
    解码JWT令牌
    
    Args:
        token: JWT令牌字符串
        
    Returns:
        dict: 解码后的载荷数据，解码失败返回None
    """
    try:
        payload = jwt.decode(token, config.JWT_SECRET_KEY, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def token_required(f):
    """
    JWT认证装饰器
    验证请求头中的JWT令牌
    
    Args:
        f: 被装饰的函数
        
    Returns:
        function: 装饰后的函数
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            if auth_header.startswith('Bearer '):
                token = auth_header[7:]
        
        if not token:
            return jsonify({
                'code': 401,
                'message': '缺少认证令牌'
            }), 401
        
        payload = decode_token(token)
        if not payload:
            return jsonify({
                'code': 401,
                'message': '令牌无效或已过期'
            }), 401
        
        request.current_user = payload
        return f(*args, **kwargs)
    
    return decorated


def admin_required(f):
    """
    管理员权限装饰器
    验证当前用户是否为管理员
    
    Args:
        f: 被装饰的函数
        
    Returns:
        function: 装饰后的函数
    """
    @wraps(f)
    @token_required
    def decorated(*args, **kwargs):
        if request.current_user.get('role') != 1:
            return jsonify({
                'code': 403,
                'message': '需要管理员权限'
            }), 403
        return f(*args, **kwargs)
    
    return decorated
