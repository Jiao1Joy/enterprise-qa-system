# -*- coding: utf-8 -*-
"""
管理员路由模块
处理管理员后台相关请求，包括用户管理、数据统计等
"""
from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify
from sqlalchemy import func
from app import db
from app.models.models import User, Document, ChatHistory, SystemLog, KnowledgeCategory
from app.utils.auth import admin_required, md5_encrypt
from app.utils.helpers import format_response

admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/users', methods=['GET'])
@admin_required
def get_users():
    """
    获取用户列表接口(管理员)
    
    参数:
        role: 角色筛选(可选)
        status: 状态筛选(可选)
        keyword: 搜索关键词(可选)
        page: 页码
        page_size: 每页数量
        
    返回:
        users: 用户列表
        total: 总数量
    """
    role = request.args.get('role', type=int)
    status = request.args.get('status', type=int)
    keyword = request.args.get('keyword', '').strip()
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    
    query = User.query
    
    if role is not None:
        query = query.filter_by(role=role)
    
    if status is not None:
        query = query.filter_by(status=status)
    
    if keyword:
        query = query.filter(
            db.or_(
                User.username.contains(keyword),
                User.real_name.contains(keyword),
                User.email.contains(keyword)
            )
        )
    
    total = query.count()
    users = query.order_by(User.create_time.desc()) \
        .offset((page - 1) * page_size) \
        .limit(page_size) \
        .all()
    
    return jsonify(format_response(200, '获取成功', {
        'users': [u.to_dict() for u in users],
        'total': total,
        'page': page,
        'page_size': page_size
    }))


@admin_bp.route('/user', methods=['POST'])
@admin_required
def add_user():
    """
    添加用户接口(管理员)
    
    请求体:
        username: 用户名
        password: 密码
        real_name: 真实姓名
        email: 邮箱
        role: 角色
        
    返回:
        添加结果
    """
    data = request.get_json()
    
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    real_name = data.get('real_name', '').strip()
    email = data.get('email', '').strip()
    role = data.get('role', 0)
    
    if not username or not password:
        return jsonify(format_response(400, '用户名和密码不能为空')), 400
    
    existing = User.query.filter_by(username=username).first()
    if existing:
        return jsonify(format_response(400, '用户名已存在')), 400
    
    user = User(
        username=username,
        password=md5_encrypt(password),
        real_name=real_name or username,
        email=email,
        role=role,
        status=1
    )
    db.session.add(user)
    db.session.commit()
    
    return jsonify(format_response(200, '添加成功', user.to_dict()))


@admin_bp.route('/user/<int:user_id>', methods=['PUT'])
@admin_required
def update_user(user_id):
    """
    更新用户信息接口(管理员)
    
    参数:
        user_id: 用户ID
        
    请求体:
        real_name: 真实姓名
        email: 邮箱
        role: 角色
        status: 状态
        
    返回:
        更新结果
    """
    user = User.query.get(user_id)
    
    if not user:
        return jsonify(format_response(404, '用户不存在')), 404
    
    data = request.get_json()
    
    if 'real_name' in data:
        user.real_name = data['real_name'].strip() if data['real_name'] else None
    if 'email' in data:
        user.email = data['email'].strip() if data['email'] else None
    if 'role' in data:
        user.role = data['role']
    if 'status' in data:
        user.status = data['status']
    
    db.session.commit()
    
    return jsonify(format_response(200, '更新成功', user.to_dict()))


@admin_bp.route('/user/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(user_id):
    """
    删除用户接口(管理员)
    
    参数:
        user_id: 用户ID
        
    返回:
        删除结果
    """
    user = User.query.get(user_id)
    
    if not user:
        return jsonify(format_response(404, '用户不存在')), 404
    
    if user.role == 1:
        admin_count = User.query.filter_by(role=1).count()
        if admin_count <= 1:
            return jsonify(format_response(400, '不能删除最后一个管理员账户')), 400
    
    db.session.delete(user)
    db.session.commit()
    
    return jsonify(format_response(200, '删除成功'))


@admin_bp.route('/user/<int:user_id>/reset-password', methods=['POST'])
@admin_required
def reset_user_password(user_id):
    """
    重置用户密码接口(管理员)
    
    参数:
        user_id: 用户ID
        
    请求体:
        new_password: 新密码
        
    返回:
        重置结果
    """
    user = User.query.get(user_id)
    
    if not user:
        return jsonify(format_response(404, '用户不存在')), 404
    
    data = request.get_json()
    new_password = data.get('new_password', '123456').strip()
    
    user.password = md5_encrypt(new_password)
    db.session.commit()
    
    return jsonify(format_response(200, '密码重置成功'))


@admin_bp.route('/statistics', methods=['GET'])
@admin_required
def get_statistics():
    """
    获取统计数据接口(管理员)
    用于首页数据展示
    
    返回:
        statistics: 统计数据
    """
    total_users = User.query.count()
    total_documents = Document.query.count()
    total_questions = ChatHistory.query.count()
    total_categories = KnowledgeCategory.query.count()
    
    today = datetime.now().date()
    today_start = datetime.combine(today, datetime.min.time())
    
    today_questions = ChatHistory.query.filter(
        ChatHistory.create_time >= today_start
    ).count()
    
    today_users = User.query.filter(
        User.create_time >= today_start
    ).count()
    
    avg_response_time = db.session.query(
        func.avg(ChatHistory.response_time)
    ).scalar() or 0
    
    avg_rating = db.session.query(
        func.avg(ChatHistory.rating)
    ).filter(ChatHistory.rating.isnot(None)).scalar() or 0
    
    return jsonify(format_response(200, '获取成功', {
        'total_users': total_users,
        'total_documents': total_documents,
        'total_questions': total_questions,
        'total_categories': total_categories,
        'today_questions': today_questions,
        'today_users': today_users,
        'avg_response_time': round(float(avg_response_time), 2),
        'avg_rating': round(float(avg_rating), 1)
    }))


@admin_bp.route('/chart/questions', methods=['GET'])
@admin_required
def get_questions_chart():
    """
    获取问答趋势图表数据接口(管理员)
    
    参数:
        days: 统计天数(默认7天)
        
    返回:
        chart_data: 图表数据
    """
    days = int(request.args.get('days', 7))
    
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days - 1)
    
    results = db.session.query(
        func.date(ChatHistory.create_time).label('date'),
        func.count(ChatHistory.id).label('count')
    ).filter(
        func.date(ChatHistory.create_time) >= start_date
    ).group_by(
        func.date(ChatHistory.create_time)
    ).all()
    
    date_dict = {str(r.date): r.count for r in results}
    
    chart_data = []
    for i in range(days):
        date = start_date + timedelta(days=i)
        chart_data.append({
            'date': str(date),
            'count': date_dict.get(str(date), 0)
        })
    
    return jsonify(format_response(200, '获取成功', {
        'chart_data': chart_data
    }))


@admin_bp.route('/chart/categories', methods=['GET'])
@admin_required
def get_categories_chart():
    """
    获取文档分类分布图表数据接口(管理员)
    
    返回:
        chart_data: 图表数据
    """
    results = db.session.query(
        KnowledgeCategory.name,
        func.count(Document.id).label('count')
    ).outerjoin(
        Document, KnowledgeCategory.id == Document.category_id
    ).group_by(
        KnowledgeCategory.id
    ).all()
    
    chart_data = []
    for r in results:
        chart_data.append({
            'name': r.name,
            'value': r.count
        })
    
    return jsonify(format_response(200, '获取成功', {
        'chart_data': chart_data
    }))


@admin_bp.route('/chart/users', methods=['GET'])
@admin_required
def get_users_chart():
    """
    获取用户活跃度图表数据接口(管理员)
    
    参数:
        days: 统计天数(默认7天)
        
    返回:
        chart_data: 图表数据
    """
    days = int(request.args.get('days', 7))
    
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days - 1)
    
    results = db.session.query(
        func.date(ChatHistory.create_time).label('date'),
        func.count(func.distinct(ChatHistory.user_id)).label('active_users')
    ).filter(
        func.date(ChatHistory.create_time) >= start_date
    ).group_by(
        func.date(ChatHistory.create_time)
    ).all()
    
    date_dict = {str(r.date): r.active_users for r in results}
    
    chart_data = []
    for i in range(days):
        date = start_date + timedelta(days=i)
        chart_data.append({
            'date': str(date),
            'active_users': date_dict.get(str(date), 0)
        })
    
    return jsonify(format_response(200, '获取成功', {
        'chart_data': chart_data
    }))


@admin_bp.route('/logs', methods=['GET'])
@admin_required
def get_logs():
    """
    获取系统日志接口(管理员)
    
    参数:
        action: 操作类型(可选)
        user_id: 用户ID(可选)
        page: 页码
        page_size: 每页数量
        
    返回:
        logs: 日志列表
        total: 总数量
    """
    action = request.args.get('action', '').strip()
    user_id = request.args.get('user_id', type=int)
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 20))
    
    query = SystemLog.query
    
    if action:
        query = query.filter_by(action=action)
    
    if user_id:
        query = query.filter_by(user_id=user_id)
    
    total = query.count()
    logs = query.order_by(SystemLog.create_time.desc()) \
        .offset((page - 1) * page_size) \
        .limit(page_size) \
        .all()
    
    return jsonify(format_response(200, '获取成功', {
        'logs': [l.to_dict() for l in logs],
        'total': total,
        'page': page,
        'page_size': page_size
    }))
