# -*- coding: utf-8 -*-
"""
Flask应用初始化模块
创建Flask应用实例，注册蓝图，初始化扩展
"""
from flask import Flask
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from config.config import config

db = SQLAlchemy()


def create_app():
    """
    创建Flask应用实例
    
    Returns:
        Flask: 配置完成的Flask应用实例
    """
    app = Flask(__name__)
    app.config.from_object(config)
    
    CORS(app, resources={
        r'/api/*': {
            'origins': '*',
            'methods': ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
            'allow_headers': ['Content-Type', 'Authorization']
        }
    })
    
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
    
    from app.routes.auth import auth_bp
    from app.routes.chat import chat_bp
    from app.routes.document import document_bp
    from app.routes.admin import admin_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(chat_bp, url_prefix='/api/chat')
    app.register_blueprint(document_bp, url_prefix='/api/document')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    
    @app.route('/api/health')
    def health_check():
        """健康检查接口"""
        return {'status': 'ok', 'message': '服务运行正常'}
    
    return app
