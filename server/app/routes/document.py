# -*- coding: utf-8 -*-
"""
文档路由模块
处理知识库文档的上传、查询、删除等请求
"""
from flask import Blueprint, request, jsonify
from app import db
from app.models.models import Document, KnowledgeCategory, SystemLog
from app.services.rag_service import rag_service
from app.utils.auth import token_required, admin_required
from app.utils.helpers import (
    allowed_file, save_upload_file, read_file_content,
    get_client_ip, format_response
)

document_bp = Blueprint('document', __name__)


@document_bp.route('/upload', methods=['POST'])
@token_required
def upload_document():
    """
    上传文档接口
    
    表单数据:
        file: 文档文件
        title: 文档标题
        category_id: 分类ID
        
    返回:
        上传结果
    """
    if 'file' not in request.files:
        return jsonify(format_response(400, '未选择文件')), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify(format_response(400, '未选择文件')), 400
    
    if not allowed_file(file.filename):
        return jsonify(format_response(400, f'不支持的文件类型，允许的类型: {", ".join(["." + ext for ext in ["txt", "pdf", "doc", "docx", "md"]])}')), 400
    
    title = request.form.get('title', '').strip()
    category_id = request.form.get('category_id', type=int)
    
    if not title:
        title = file.filename.rsplit('.', 1)[0]
    
    user_id = request.current_user.get('user_id')
    
    file_path, original_filename, file_type, file_size = save_upload_file(file)
    
    content = read_file_content(file_path, file_type)
    
    document = Document(
        title=title,
        category_id=category_id,
        file_path=file_path,
        file_type=file_type,
        file_size=file_size,
        content=content,
        status=0,
        uploader_id=user_id
    )
    db.session.add(document)
    db.session.commit()
    
    try:
        category_name = None
        if document.category:
            category_name = document.category.name
        
        chunk_count = rag_service.add_document(
            doc_id=document.id,
            title=document.title,
            content=content,
            category=category_name
        )
        
        document.chunk_count = chunk_count
        document.status = 1
        db.session.commit()
        
        log = SystemLog(
            user_id=user_id,
            action='上传文档',
            description=f'上传文档：{title}',
            ip_address=get_client_ip()
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify(format_response(200, '上传成功', document.to_dict()))
    
    except Exception as e:
        document.status = 2
        db.session.commit()
        return jsonify(format_response(500, f'文档处理失败: {str(e)}')), 500


@document_bp.route('/list', methods=['GET'])
@token_required
def get_documents():
    """
    获取文档列表接口
    
    参数:
        category_id: 分类ID(可选)
        status: 状态(可选)
        keyword: 搜索关键词(可选)
        page: 页码
        page_size: 每页数量
        
    返回:
        documents: 文档列表
        total: 总数量
    """
    category_id = request.args.get('category_id', type=int)
    status = request.args.get('status', type=int)
    keyword = request.args.get('keyword', '').strip()
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    
    query = Document.query
    
    if category_id:
        query = query.filter_by(category_id=category_id)
    
    if status is not None:
        query = query.filter_by(status=status)
    
    if keyword:
        query = query.filter(Document.title.contains(keyword))
    
    total = query.count()
    documents = query.order_by(Document.create_time.desc()) \
        .offset((page - 1) * page_size) \
        .limit(page_size) \
        .all()
    
    return jsonify(format_response(200, '获取成功', {
        'documents': [d.to_dict() for d in documents],
        'total': total,
        'page': page,
        'page_size': page_size
    }))


@document_bp.route('/<int:doc_id>', methods=['GET'])
@token_required
def get_document(doc_id):
    """
    获取文档详情接口
    
    参数:
        doc_id: 文档ID
        
    返回:
        document: 文档详情
    """
    document = Document.query.get(doc_id)
    
    if not document:
        return jsonify(format_response(404, '文档不存在')), 404
    
    return jsonify(format_response(200, '获取成功', document.to_dict()))


@document_bp.route('/<int:doc_id>', methods=['DELETE'])
@token_required
def delete_document(doc_id):
    """
    删除文档接口
    
    参数:
        doc_id: 文档ID
        
    返回:
        删除结果
    """
    document = Document.query.get(doc_id)
    
    if not document:
        return jsonify(format_response(404, '文档不存在')), 404
    
    user_id = request.current_user.get('user_id')
    
    try:
        rag_service.remove_document(doc_id)
    except Exception as e:
        print(f"从向量库删除文档失败: {e}")
    
    if document.file_path:
        import os
        try:
            if os.path.exists(document.file_path):
                os.remove(document.file_path)
        except Exception as e:
            print(f"删除文件失败: {e}")
    
    log = SystemLog(
        user_id=user_id,
        action='删除文档',
        description=f'删除文档：{document.title}',
        ip_address=get_client_ip()
    )
    db.session.add(log)
    
    db.session.delete(document)
    db.session.commit()
    
    return jsonify(format_response(200, '删除成功'))


@document_bp.route('/categories', methods=['GET'])
@token_required
def get_categories():
    """
    获取文档分类列表接口
    
    返回:
        categories: 分类列表
    """
    categories = KnowledgeCategory.query.order_by(KnowledgeCategory.id).all()
    
    return jsonify(format_response(200, '获取成功', {
        'categories': [c.to_dict() for c in categories]
    }))


@document_bp.route('/category', methods=['POST'])
@admin_required
def add_category():
    """
    添加文档分类接口(管理员)
    
    请求体:
        name: 分类名称
        description: 分类描述
        
    返回:
        添加结果
    """
    data = request.get_json()
    
    name = data.get('name', '').strip()
    description = data.get('description', '').strip()
    
    if not name:
        return jsonify(format_response(400, '分类名称不能为空')), 400
    
    existing = KnowledgeCategory.query.filter_by(name=name).first()
    if existing:
        return jsonify(format_response(400, '分类名称已存在')), 400
    
    category = KnowledgeCategory(
        name=name,
        description=description
    )
    db.session.add(category)
    db.session.commit()
    
    return jsonify(format_response(200, '添加成功', category.to_dict()))


@document_bp.route('/category/<int:category_id>', methods=['PUT'])
@admin_required
def update_category(category_id):
    """
    更新文档分类接口(管理员)
    
    参数:
        category_id: 分类ID
        
    请求体:
        name: 分类名称
        description: 分类描述
        
    返回:
        更新结果
    """
    category = KnowledgeCategory.query.get(category_id)
    
    if not category:
        return jsonify(format_response(404, '分类不存在')), 404
    
    data = request.get_json()
    
    name = data.get('name', '').strip()
    description = data.get('description', '').strip()
    
    if name:
        existing = KnowledgeCategory.query.filter(
            KnowledgeCategory.name == name,
            KnowledgeCategory.id != category_id
        ).first()
        if existing:
            return jsonify(format_response(400, '分类名称已存在')), 400
        category.name = name
    
    if description is not None:
        category.description = description
    
    db.session.commit()
    
    return jsonify(format_response(200, '更新成功', category.to_dict()))


@document_bp.route('/category/<int:category_id>', methods=['DELETE'])
@admin_required
def delete_category(category_id):
    """
    删除文档分类接口(管理员)
    
    参数:
        category_id: 分类ID
        
    返回:
        删除结果
    """
    category = KnowledgeCategory.query.get(category_id)
    
    if not category:
        return jsonify(format_response(404, '分类不存在')), 404
    
    doc_count = Document.query.filter_by(category_id=category_id).count()
    if doc_count > 0:
        return jsonify(format_response(400, f'该分类下有{doc_count}个文档，无法删除')), 400
    
    db.session.delete(category)
    db.session.commit()
    
    return jsonify(format_response(200, '删除成功'))
