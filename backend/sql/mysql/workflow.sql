/*
 Navicat Premium Dump SQL

 Source Server         : bastion
 Source Server Type    : MySQL
 Source Server Version : 80044 (8.0.44)
 Source Host           : localhost:33062
 Source Schema         : bastion

 Target Server Type    : MySQL
 Target Server Version : 80044 (8.0.44)
 File Encoding         : 65001

 Date: 14/01/2026 14:59:36
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for workflow
-- ----------------------------
DROP TABLE IF EXISTS `workflow`;
CREATE TABLE `workflow` (
  `id` varchar(40) NOT NULL COMMENT '流程ID',
  `name` varchar(64) DEFAULT NULL COMMENT '流程名称',
  `description` varchar(255) DEFAULT NULL COMMENT '流程描述',
  `type` varchar(64) NOT NULL DEFAULT 'schedule_once' COMMENT '流程类型',
  `tags` varchar(255) DEFAULT NULL COMMENT '标签',
  `draft` json DEFAULT NULL COMMENT '画布数据JSON',
  `status` varchar(20) NOT NULL DEFAULT 'draft' COMMENT '状态: draft/published/archived',
  `lock` tinyint(1) DEFAULT 0 COMMENT '是否锁定',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `created_by` varchar(64) DEFAULT NULL COMMENT '创建人',
  `updated_at` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `updated_by` varchar(64) DEFAULT NULL COMMENT '更新人',
  `published_at` datetime DEFAULT NULL COMMENT '发布时间',
  PRIMARY KEY (`id`),
  KEY `ix_workflow_type` (`type`),
  KEY `ix_workflow_name` (`name`),
  KEY `ix_workflow_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='营销流程表';

-- ----------------------------
-- Records of workflow
-- ----------------------------
BEGIN;
COMMIT;

SET FOREIGN_KEY_CHECKS = 1;
