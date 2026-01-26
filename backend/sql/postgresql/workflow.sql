DROP TABLE IF EXISTS workflow;

CREATE TABLE workflow (
  id VARCHAR(40) NOT NULL,
  name VARCHAR(64) DEFAULT NULL,
  description VARCHAR(255) DEFAULT NULL,
  type VARCHAR(64) NOT NULL DEFAULT 'schedule_once',
  tags VARCHAR(255) DEFAULT NULL,
  draft JSONB DEFAULT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'draft',
  lock BOOLEAN DEFAULT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  created_by VARCHAR(64) DEFAULT NULL,
  updated_at TIMESTAMP DEFAULT NULL,
  updated_by VARCHAR(64) DEFAULT NULL,
  published_at TIMESTAMP DEFAULT NULL,
  PRIMARY KEY (id)
);

COMMENT ON TABLE workflow IS '营销流程表';

COMMENT ON COLUMN workflow.id IS '流程ID';
COMMENT ON COLUMN workflow.name IS '流程名称';
COMMENT ON COLUMN workflow.description IS '流程描述';
COMMENT ON COLUMN workflow.type IS '流程类型';
COMMENT ON COLUMN workflow.tags IS '分组标签';
COMMENT ON COLUMN workflow.draft IS '画布数据JSON';
COMMENT ON COLUMN workflow.status IS '状态: draft/published/archived';
COMMENT ON COLUMN workflow.lock IS '是否锁定';
COMMENT ON COLUMN workflow.created_at IS '创建时间';
COMMENT ON COLUMN workflow.created_by IS '创建人';
COMMENT ON COLUMN workflow.updated_at IS '更新时间';
COMMENT ON COLUMN workflow.updated_by IS '更新人';
COMMENT ON COLUMN workflow.published_at IS '发布时间';

CREATE INDEX ix_workflow_type ON workflow(type);
CREATE INDEX ix_workflow_name ON workflow(name);
CREATE INDEX ix_workflow_status ON workflow(status);
