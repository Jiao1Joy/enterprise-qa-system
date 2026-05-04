-- =============================================
-- 企业内部知识库问答系统数据库初始化脚本
-- 数据库名: db_enterprise_qa
-- 端口: 3308
-- =============================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS db_enterprise_qa DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE db_enterprise_qa;

-- =============================================
-- 用户表
-- 存储系统用户信息，包括管理员和普通用户
-- =============================================
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- =============================================
-- 知识库分类表
-- 管理知识库的分类信息
-- =============================================
DROP TABLE IF EXISTS `knowledge_category`;
CREATE TABLE `knowledge_category` (
    `id` INT AUTO_INCREMENT PRIMARY KEY COMMENT '分类ID',
    `name` VARCHAR(100) NOT NULL COMMENT '分类名称',
    `description` TEXT COMMENT '分类描述',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='知识库分类表';

-- =============================================
-- 知识库文档表
-- 存储上传的文档信息
-- =============================================
DROP TABLE IF EXISTS `documents`;
CREATE TABLE `documents` (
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
    INDEX `idx_uploader` (`uploader_id`),
    FOREIGN KEY (`category_id`) REFERENCES `knowledge_category`(`id`) ON DELETE SET NULL,
    FOREIGN KEY (`uploader_id`) REFERENCES `users`(`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='知识库文档表';

-- =============================================
-- 问答历史表
-- 记录用户的问答历史
-- =============================================
DROP TABLE IF EXISTS `chat_history`;
CREATE TABLE `chat_history` (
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
    INDEX `idx_create_time` (`create_time`),
    FOREIGN KEY (`user_id`) REFERENCES `users`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='问答历史表';

-- =============================================
-- 系统日志表
-- 记录系统操作日志
-- =============================================
DROP TABLE IF EXISTS `system_logs`;
CREATE TABLE `system_logs` (
    `id` INT AUTO_INCREMENT PRIMARY KEY COMMENT '日志ID',
    `user_id` INT COMMENT '操作用户ID',
    `action` VARCHAR(100) NOT NULL COMMENT '操作类型',
    `description` TEXT COMMENT '操作描述',
    `ip_address` VARCHAR(50) COMMENT 'IP地址',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_user` (`user_id`),
    INDEX `idx_action` (`action`),
    INDEX `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统日志表';

-- =============================================
-- 插入测试数据
-- =============================================

-- 插入用户数据
-- 密码: 123456 的MD5值: e10adc3949ba59abbe56e057f20f883e
INSERT INTO `users` (`username`, `password`, `real_name`, `email`, `role`, `status`) VALUES
('admin', 'e10adc3949ba59abbe56e057f20f883e', '系统管理员', 'admin@enterprise.com', 1, 1),
('user01', 'e10adc3949ba59abbe56e057f20f883e', '张三', 'zhangsan@enterprise.com', 0, 1),
('user02', 'e10adc3949ba59abbe56e057f20f883e', '李四', 'lisi@enterprise.com', 0, 1),
('user03', 'e10adc3949ba59abbe56e057f20f883e', '王五', 'wangwu@enterprise.com', 0, 1);

-- 插入知识库分类
INSERT INTO `knowledge_category` (`name`, `description`) VALUES
('公司制度', '公司内部规章制度文档'),
('技术文档', '技术规范和开发文档'),
('产品手册', '产品使用说明和操作手册'),
('培训资料', '员工培训相关资料'),
('FAQ', '常见问题解答');

-- 插入测试文档
INSERT INTO `documents` (`title`, `category_id`, `file_type`, `content`, `chunk_count`, `status`, `uploader_id`) VALUES
('员工手册2024版', 1, 'txt', '第一章 总则\n\n第一条 为规范公司管理，维护员工权益，特制定本手册。\n\n第二条 本手册适用于公司全体员工。\n\n第三条 公司倡导"诚信、创新、协作、共赢"的企业文化。\n\n第二章 工作时间\n\n第四条 标准工作时间为每周五天，每天8小时。\n\n第五条 工作时间为上午9:00-12:00，下午13:30-18:30。\n\n第三章 请假制度\n\n第六条 员工请假需提前申请，经部门主管批准后方可生效。\n\n第七条 年假：工作满一年后，可享受5天带薪年假。', 3, 1, 1),
('Python开发规范', 2, 'txt', 'Python开发规范\n\n1. 代码风格\n- 遵循PEP8规范\n- 使用4个空格缩进\n- 每行代码不超过120个字符\n\n2. 命名规范\n- 变量名使用小写字母和下划线\n- 类名使用驼峰命名法\n- 常量使用全大写字母\n\n3. 注释规范\n- 函数必须有文档字符串\n- 复杂逻辑需要添加注释说明\n\n4. 代码审查\n- 所有代码必须经过代码审查才能合并', 4, 1, 1),
('产品使用指南', 3, 'txt', '产品使用指南\n\n一、产品概述\n本产品是一款企业级知识库问答系统，支持智能问答和知识管理。\n\n二、快速开始\n1. 登录系统\n使用分配的账号密码登录系统。\n\n2. 开始提问\n在问答界面输入您的问题，系统将自动检索相关知识并给出回答。\n\n三、常见问题\nQ: 如何修改密码？\nA: 点击右上角头像，选择"个人设置"，在密码设置页面修改。\n\nQ: 如何查看历史问答？\nA: 在问答界面左侧可以看到历史会话列表。', 3, 1, 1);

-- 插入测试问答历史
INSERT INTO `chat_history` (`user_id`, `session_id`, `question`, `answer`, `source_docs`, `response_time`, `rating`) VALUES
(2, 'session_001', '公司的工作时间是怎样的？', '根据员工手册规定，标准工作时间为每周五天，每天8小时。具体时间为上午9:00-12:00，下午13:30-18:30。', '["员工手册2024版"]', 1.5, 5),
(2, 'session_001', '年假有多少天？', '根据员工手册第七条规定，工作满一年后，可享受5天带薪年假。', '["员工手册2024版"]', 1.2, 4),
(3, 'session_002', 'Python代码命名有什么规范？', '根据Python开发规范：变量名使用小写字母和下划线，类名使用驼峰命名法，常量使用全大写字母。', '["Python开发规范"]', 1.8, 5);

-- 插入系统日志
INSERT INTO `system_logs` (`user_id`, `action`, `description`, `ip_address`) VALUES
(1, '登录', '管理员登录系统', '127.0.0.1'),
(1, '上传文档', '上传文档：员工手册2024版', '127.0.0.1'),
(2, '登录', '用户登录系统', '127.0.0.1'),
(2, '提问', '发起问答：公司的工作时间是怎样的？', '127.0.0.1');

-- 查询验证
SELECT '数据库初始化完成!' AS message;
SELECT COUNT(*) AS user_count FROM users;
SELECT COUNT(*) AS category_count FROM knowledge_category;
SELECT COUNT(*) AS document_count FROM documents;
