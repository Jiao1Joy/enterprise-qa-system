# -*- coding: utf-8 -*-
"""
辅助工具模块
提供通用辅助函数
"""
import os
import uuid
import json
from datetime import datetime
from flask import request
from config.config import config


def allowed_file(filename):
    """
    检查文件扩展名是否允许上传
    
    Args:
        filename: 文件名
        
    Returns:
        bool: 是否允许上传
    """
    if '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in config.ALLOWED_EXTENSIONS


def save_upload_file(file):
    """
    保存上传的文件
    
    Args:
        file: Flask上传的文件对象
        
    Returns:
        tuple: (文件保存路径, 文件名, 文件类型, 文件大小)
    """
    if not os.path.exists(config.UPLOAD_FOLDER):
        os.makedirs(config.UPLOAD_FOLDER)
    
    original_filename = file.filename
    file_ext = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else ''
    
    unique_filename = f"{uuid.uuid4().hex}.{file_ext}" if file_ext else uuid.uuid4().hex
    file_path = os.path.join(config.UPLOAD_FOLDER, unique_filename)
    
    file.save(file_path)
    file_size = os.path.getsize(file_path)
    
    return file_path, original_filename, file_ext, file_size


def read_file_content(file_path, file_type):
    """
    读取文件内容
    
    Args:
        file_path: 文件路径
        file_type: 文件类型
        
    Returns:
        str: 文件内容
    """
    if file_type == 'txt' or file_type == 'md':
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    elif file_type == 'pdf':
        try:
            import PyPDF2
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                content = ''
                for page in reader.pages:
                    content += page.extract_text() + '\n'
                return content
        except ImportError:
            return ''
    elif file_type == 'docx':
        try:
            from docx import Document
            doc = Document(file_path)
            content = ''
            for para in doc.paragraphs:
                content += para.text + '\n'
            return content
        except ImportError:
            return ''
    elif file_type == 'doc':
        try:
            import subprocess
            result = subprocess.run(
                ['antiword', file_path],
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                return result.stdout
            return ''
        except:
            return ''
    else:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except:
            return ''


def generate_session_id():
    """
    生成会话ID
    
    Returns:
        str: 唯一的会话ID
    """
    return uuid.uuid4().hex


def get_client_ip():
    """
    获取客户端IP地址
    
    Returns:
        str: 客户端IP地址
    """
    if request.environ.get('HTTP_X_FORWARDED_FOR'):
        return request.environ['HTTP_X_FORWARDED_FOR'].split(',')[0].strip()
    return request.environ.get('REMOTE_ADDR', '127.0.0.1')


def format_response(code=200, message='操作成功', data=None):
    """
    格式化API响应
    
    Args:
        code: 状态码
        message: 响应消息
        data: 响应数据
        
    Returns:
        dict: 格式化的响应字典
    """
    response = {
        'code': code,
        'message': message
    }
    if data is not None:
        response['data'] = data
    return response


def parse_json_list(json_str):
    """
    解析JSON列表字符串
    
    Args:
        json_str: JSON字符串
        
    Returns:
        list: 解析后的列表
    """
    if not json_str:
        return []
    try:
        return json.loads(json_str)
    except:
        return []
