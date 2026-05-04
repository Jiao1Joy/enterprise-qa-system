# -*- coding: utf-8 -*-
"""
认证路由模块
处理用户登录、注册、登出等认证相关请求
"""
from flask import Blueprint, request, jsonify
from app import db
from app.models.models import User, SystemLog
from app.utils.auth import md5_encrypt, generate_token, token_required
from app.utils.helpers import get_client_ip, format_response

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    用户登录接口
    
    请求体:
        username: 用户名
        password: 密码
        
    返回:
        token: JWT令牌
        user: 用户信息
    """
    data = request.get_json()
    
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    
    if not username or not password:
        return jsonify(format_response(400, '用户名和密码不能为空')), 400
    
    user = User.query.filter_by(username=username).first()
    
    if not user:
        return jsonify(format_response(401, '用户不存在')), 401
    
    if user.status != 1:
        return jsonify(format_response(403, '账户已被禁用')), 403
    
    encrypted_password = md5_encrypt(password)
    if user.password != encrypted_password:
        return jsonify(format_response(401, '密码错误')), 401
    
    token = generate_token(user.id, user.username, user.role)
    
    log = SystemLog(
        user_id=user.id,
        action='登录',
        description=f'用户 {user.username} 登录系统',
        ip_address=get_client_ip()
    )
    db.session.add(log)
    db.session.commit()
    
    return jsonify(format_response(200, '登录成功', {
        'token': token,
        'user': user.to_dict()
    }))


@auth_bp.route('/register', methods=['POST'])
def register():
    """
    用户注册接口
    
    请求体:
        username: 用户名
        password: 密码
        real_name: 真实姓名
        email: 邮箱
        
    返回:
        注册结果
    """
    data = request.get_json()
    
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    real_name = data.get('real_name', '').strip()
    email = data.get('email', '').strip()
    
    if not username or not password:
        return jsonify(format_response(400, '用户名和密码不能为空')), 400
    
    if len(username) < 3 or len(username) > 50:
        return jsonify(format_response(400, '用户名长度应在3-50个字符之间')), 400
    
    if len(password) < 6:
        return jsonify(format_response(400, '密码长度不能少于6个字符')), 400
    
    existing_user = User.query.filter_by(username=username).first()
    if existing_user:
        return jsonify(format_response(400, '用户名已存在')), 400
    
    user = User(
        username=username,
        password=md5_encrypt(password),
        real_name=real_name or username,
        email=email,
        role=0,
        status=1
    )
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify(format_response(200, '注册成功', {
        'user_id': user.id,
        'username': user.username
    }))


@auth_bp.route('/logout', methods=['POST'])
@token_required
def logout():
    """
    用户登出接口
    
    返回:
        登出结果
    """
    user_id = request.current_user.get('user_id')
    
    log = SystemLog(
        user_id=user_id,
        action='登出',
        description='用户登出系统',
        ip_address=get_client_ip()
    )
    db.session.add(log)
    db.session.commit()
    
    return jsonify(format_response(200, '登出成功'))


@auth_bp.route('/info', methods=['GET'])
@token_required
def get_user_info():
    """
    获取当前用户信息接口
    
    返回:
        user: 用户信息
    """
    user_id = request.current_user.get('user_id')
    user = User.query.get(user_id)
    
    if not user:
        return jsonify(format_response(404, '用户不存在')), 404
    
    return jsonify(format_response(200, '获取成功', user.to_dict()))


@auth_bp.route('/change-password', methods=['POST'])
@token_required
def change_password():
    """
    修改密码接口
    
    请求体:
        old_password: 原密码
        new_password: 新密码
        
    返回:
        修改结果
    """
    data = request.get_json()
    
    old_password = data.get('old_password', '').strip()
    new_password = data.get('new_password', '').strip()
    
    if not old_password or not new_password:
        return jsonify(format_response(400, '原密码和新密码不能为空')), 400
    
    if len(new_password) < 6:
        return jsonify(format_response(400, '新密码长度不能少于6个字符')), 400
    
    user_id = request.current_user.get('user_id')
    user = User.query.get(user_id)
    
    if not user:
        return jsonify(format_response(404, '用户不存在')), 404
    
    if user.password != md5_encrypt(old_password):
        return jsonify(format_response(400, '原密码错误')), 400
    
    user.password = md5_encrypt(new_password)
    db.session.commit()
    
    return jsonify(format_response(200, '密码修改成功'))
