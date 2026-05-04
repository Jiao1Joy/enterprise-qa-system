# -*- coding: utf-8 -*-
"""
聊天路由模块
处理用户问答相关请求
"""
import json
from flask import Blueprint, request, jsonify
from app import db
from app.models.models import ChatHistory, SystemLog
from app.services.rag_service import rag_service
from app.utils.auth import token_required
from app.utils.helpers import get_client_ip, generate_session_id, format_response

chat_bp = Blueprint('chat', __name__)


@chat_bp.route('/query', methods=['POST'])
@token_required
def query():
    """
    问答查询接口
    
    请求体:
        question: 用户问题
        session_id: 会话ID(可选)
        
    返回:
        answer: AI回答
        source_docs: 引用的文档来源
        session_id: 会话ID
    """
    data = request.get_json()
    
    question = data.get('question', '').strip()
    session_id = data.get('session_id', '').strip()
    
    if not question:
        return jsonify(format_response(400, '问题不能为空')), 400
    
    if not session_id:
        session_id = generate_session_id()
    
    user_id = request.current_user.get('user_id')
    
    result = rag_service.query(question)
    
    chat_history = ChatHistory(
        user_id=user_id,
        session_id=session_id,
        question=question,
        answer=result['answer'],
        source_docs=json.dumps(result['source_docs'], ensure_ascii=False),
        response_time=result['response_time']
    )
    db.session.add(chat_history)
    
    log = SystemLog(
        user_id=user_id,
        action='提问',
        description=f'发起问答：{question[:50]}...',
        ip_address=get_client_ip()
    )
    db.session.add(log)
    db.session.commit()
    
    return jsonify(format_response(200, '查询成功', {
        'answer': result['answer'],
        'source_docs': result['source_docs'],
        'response_time': result['response_time'],
        'session_id': session_id,
        'history_id': chat_history.id
    }))


@chat_bp.route('/history', methods=['GET'])
@token_required
def get_history():
    """
    获取问答历史接口
    
    参数:
        session_id: 会话ID(可选)
        page: 页码
        page_size: 每页数量
        
    返回:
        histories: 问答历史列表
        total: 总数量
    """
    user_id = request.current_user.get('user_id')
    session_id = request.args.get('session_id', '').strip()
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 20))
    
    query = ChatHistory.query.filter_by(user_id=user_id)
    
    if session_id:
        query = query.filter_by(session_id=session_id)
    
    total = query.count()
    histories = query.order_by(ChatHistory.create_time.desc()) \
        .offset((page - 1) * page_size) \
        .limit(page_size) \
        .all()
    
    return jsonify(format_response(200, '获取成功', {
        'histories': [h.to_dict() for h in histories],
        'total': total,
        'page': page,
        'page_size': page_size
    }))


@chat_bp.route('/sessions', methods=['GET'])
@token_required
def get_sessions():
    """
    获取会话列表接口
    
    返回:
        sessions: 会话列表
    """
    user_id = request.current_user.get('user_id')
    
    sessions = db.session.query(
        ChatHistory.session_id,
        db.func.min(ChatHistory.create_time).label('first_time'),
        db.func.max(ChatHistory.create_time).label('last_time'),
        db.func.count(ChatHistory.id).label('message_count')
    ).filter(
        ChatHistory.user_id == user_id,
        ChatHistory.session_id.isnot(None)
    ).group_by(
        ChatHistory.session_id
    ).order_by(
        db.desc('last_time')
    ).limit(50).all()
    
    session_list = []
    for s in sessions:
        first_question = ChatHistory.query.filter_by(
            session_id=s.session_id
        ).order_by(ChatHistory.create_time.asc()).first()
        
        session_list.append({
            'session_id': s.session_id,
            'first_time': s.first_time.strftime('%Y-%m-%d %H:%M:%S') if s.first_time else None,
            'last_time': s.last_time.strftime('%Y-%m-%d %H:%M:%S') if s.last_time else None,
            'message_count': s.message_count,
            'title': first_question.question[:30] + '...' if first_question and len(first_question.question) > 30 else (first_question.question if first_question else '新对话')
        })
    
    return jsonify(format_response(200, '获取成功', {
        'sessions': session_list
    }))


@chat_bp.route('/rating', methods=['POST'])
@token_required
def rate_answer():
    """
    评价回答接口
    
    请求体:
        history_id: 问答历史ID
        rating: 评分(1-5)
        
    返回:
        评价结果
    """
    data = request.get_json()
    
    history_id = data.get('history_id')
    rating = data.get('rating')
    
    if not history_id or not rating:
        return jsonify(format_response(400, '缺少必要参数')), 400
    
    if rating < 1 or rating > 5:
        return jsonify(format_response(400, '评分应在1-5之间')), 400
    
    user_id = request.current_user.get('user_id')
    
    history = ChatHistory.query.filter_by(id=history_id, user_id=user_id).first()
    
    if not history:
        return jsonify(format_response(404, '问答记录不存在')), 404
    
    history.rating = rating
    db.session.commit()
    
    return jsonify(format_response(200, '评价成功'))


@chat_bp.route('/delete/<int:history_id>', methods=['DELETE'])
@token_required
def delete_history(history_id):
    """
    删除问答历史接口
    
    参数:
        history_id: 问答历史ID
        
    返回:
        删除结果
    """
    user_id = request.current_user.get('user_id')
    
    history = ChatHistory.query.filter_by(id=history_id, user_id=user_id).first()
    
    if not history:
        return jsonify(format_response(404, '问答记录不存在')), 404
    
    db.session.delete(history)
    db.session.commit()
    
    return jsonify(format_response(200, '删除成功'))
