# -*- coding: utf-8 -*-
"""
数据库初始化脚本
直接通过Python执行SQL初始化数据库
"""
import pymysql
from pymysql import Error

DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '123456',
    'charset': 'utf8mb4'
}

DB_NAME = 'db_enterprise_qa'


def init_database():
    """
    初始化数据库
    """
    connection = None
    try:
        print("正在连接MySQL服务器...")
        connection = pymysql.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        print("正在创建数据库...")
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME} DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        cursor.execute(f"USE {DB_NAME}")
        print(f"✅ 数据库 {DB_NAME} 已创建/选中")
        
        print("正在创建用户表...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS `users` (
                `id` INT AUTO_INCREMENT PRIMARY KEY COMMENT '用户ID',
                `username` VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名',
                `password` VARCHAR(64) NOT NULL COMMENT '密码(MD5加密)',
                `real_name` VARCHAR(50) COMMENT '真实姓名',
                `email` VARCHAR(100) COMMENT '邮箱',
                `role` TINYINT DEFAULT 0 COMMENT '角色: 0-普通用户, 1-管理员',
                `status` TINYINT DEFAULT 1 COMMENT '状态: 0-禁用, 1-启用',
                `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                INDEX `idx_username` (`username`),
                INDEX `idx_role` (`role`)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表'
        """)
        
        print("正在创建知识库分类表...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS `knowledge_category` (
                `id` INT AUTO_INCREMENT PRIMARY KEY COMMENT '分类ID',
                `name` VARCHAR(100) NOT NULL COMMENT '分类名称',
                `description` TEXT COMMENT '分类描述',
                `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='知识库分类表'
        """)
        
        print("正在创建文档表...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS `documents` (
                `id` INT AUTO_INCREMENT PRIMARY KEY COMMENT '文档ID',
                `title` VARCHAR(255) NOT NULL COMMENT '文档标题',
                `category_id` INT COMMENT '分类ID',
                `file_path` VARCHAR(500) COMMENT '文件存储路径',
                `file_type` VARCHAR(50) COMMENT '文件类型',
                `file_size` BIGINT COMMENT '文件大小(字节)',
                `content` LONGTEXT COMMENT '文档内容',
                `chunk_count` INT DEFAULT 0 COMMENT '分块数量',
                `status` TINYINT DEFAULT 0 COMMENT '状态: 0-处理中, 1-已完成, 2-处理失败',
                `uploader_id` INT COMMENT '上传者ID',
                `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                INDEX `idx_category` (`category_id`),
                INDEX `idx_status` (`status`),
                INDEX `idx_uploader` (`uploader_id`)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='知识库文档表'
        """)
        
        print("正在创建问答历史表...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS `chat_history` (
                `id` INT AUTO_INCREMENT PRIMARY KEY COMMENT '记录ID',
                `user_id` INT NOT NULL COMMENT '用户ID',
                `session_id` VARCHAR(64) COMMENT '会话ID',
                `question` TEXT NOT NULL COMMENT '用户问题',
                `answer` LONGTEXT COMMENT 'AI回答',
                `source_docs` TEXT COMMENT '引用的文档来源(JSON格式)',
                `response_time` FLOAT COMMENT '响应时间(秒)',
                `rating` TINYINT COMMENT '用户评分: 1-5分',
                `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                INDEX `idx_user` (`user_id`),
                INDEX `idx_session` (`session_id`),
                INDEX `idx_create_time` (`create_time`)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='问答历史表'
        """)
        
        print("正在创建系统日志表...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS `system_logs` (
                `id` INT AUTO_INCREMENT PRIMARY KEY COMMENT '日志ID',
                `user_id` INT COMMENT '操作用户ID',
                `action` VARCHAR(100) NOT NULL COMMENT '操作类型',
                `description` TEXT COMMENT '操作描述',
                `ip_address` VARCHAR(50) COMMENT 'IP地址',
                `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                INDEX `idx_user` (`user_id`),
                INDEX `idx_action` (`action`),
                INDEX `idx_create_time` (`create_time`)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统日志表'
        """)
        
        print("正在插入测试数据...")
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                INSERT INTO `users` (`username`, `password`, `real_name`, `email`, `role`, `status`) VALUES
                ('admin', 'e10adc3949ba59abbe56e057f20f883e', '系统管理员', 'admin@enterprise.com', 1, 1),
                ('user01', 'e10adc3949ba59abbe56e057f20f883e', '张三', 'zhangsan@enterprise.com', 0, 1),
                ('user02', 'e10adc3949ba59abbe56e057f20f883e', '李四', 'lisi@enterprise.com', 0, 1),
                ('user03', 'e10adc3949ba59abbe56e057f20f883e', '王五', 'wangwu@enterprise.com', 0, 1)
            """)
        
        cursor.execute("SELECT COUNT(*) FROM knowledge_category")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                INSERT INTO `knowledge_category` (`name`, `description`) VALUES
                ('产品使用指南', '产品使用说明和操作手册'),
                ('公司规章制度', '公司内部规章制度文档'),
                ('技术开发规范', '技术规范和开发文档')
            """)
        
        cursor.execute("SELECT COUNT(*) FROM documents")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                INSERT INTO `documents` (`title`, `category_id`, `file_type`, `content`, `chunk_count`, `status`, `uploader_id`) VALUES
                ('员工手册2024版', 2, 'txt', '第一章 总则\n\n第一条 为规范公司管理，维护员工权益，特制定本手册。\n\n第二条 本手册适用于公司全体员工。\n\n第三条 公司倡导"诚信、创新、协作、共赢"的企业文化。\n\n第二章 工作时间\n\n第四条 标准工作时间为每周五天，每天8小时。\n\n第五条 工作时间为上午9:00-12:00，下午13:30-18:30。\n\n第三章 请假制度\n\n第六条 员工请假需提前申请，经部门主管批准后方可生效。\n\n第七条 年假：工作满一年后，可享受5天带薪年假。', 3, 1, 1),
                ('Python开发规范', 3, 'txt', 'Python开发规范\n\n1. 代码风格\n- 遵循PEP8规范\n- 使用4个空格缩进\n- 每行代码不超过120个字符\n\n2. 命名规范\n- 变量名使用小写字母和下划线\n- 类名使用驼峰命名法\n- 常量使用全大写字母\n\n3. 注释规范\n- 函数必须有文档字符串\n- 复杂逻辑需要添加注释说明\n\n4. 代码审查\n- 所有代码必须经过代码审查才能合并', 4, 1, 1),
                ('知识库系统使用手册', 1, 'txt', '产品使用指南\n\n一、产品概述\n本产品是一款企业级知识库问答系统，支持智能问答和知识管理。\n\n二、快速开始\n1. 登录系统\n使用分配的账号密码登录系统。\n\n2. 开始提问\n在问答界面输入您的问题，系统将自动检索相关知识并给出回答。\n\n三、常见问题\nQ: 如何修改密码？\nA: 点击右上角头像，选择"个人设置"，在密码设置页面修改。\n\nQ: 如何查看历史问答？\nA: 在问答界面左侧可以看到历史会话列表。', 3, 1, 1)
            """)
        
        connection.commit()
        
        print("\n✅ 数据库初始化成功！")
        
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM knowledge_category")
        cat_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM documents")
        doc_count = cursor.fetchone()[0]
        
        print(f"   - 用户数量: {user_count}")
        print(f"   - 分类数量: {cat_count}")
        print(f"   - 文档数量: {doc_count}")
        
        print("\n测试账号:")
        print("   管理员: admin / 123456")
        print("   用户: user01 / 123456")
        
    except Error as e:
        print(f"❌ 数据库错误: {e}")
        print("\n请检查:")
        print("  1. MySQL服务是否已启动")
        print("  2. 端口是否正确 (当前: 3306)")
        print("  3. 用户名密码是否正确")
    finally:
        if connection:
            connection.close()


if __name__ == '__main__':
    print("=" * 50)
    print("企业知识库问答系统 - 数据库初始化")
    print("=" * 50)
    print(f"MySQL地址: {DB_CONFIG['host']}:{DB_CONFIG['port']}")
    print(f"MySQL用户: {DB_CONFIG['user']}")
    print("-" * 50)
    
    init_database()
    
    print("-" * 50)
    input("按回车键退出...")
