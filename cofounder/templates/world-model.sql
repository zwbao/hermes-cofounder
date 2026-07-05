-- world-model.sql — 通用世界模型 schema（范式不变量：事实 ⊥ 判断）
-- 参考实现：SQLite + FTS5。可移植到任何存储，但分层语义必须保留。
-- 设计依据见 PARADIGM.md §3。

PRAGMA journal_mode = WAL;

-- 实体：项目 / 人 / 外部资源（company.yaml bootstrap 灌入，感知层持续更新）
CREATE TABLE IF NOT EXISTS entities (
  id          INTEGER PRIMARY KEY,
  kind        TEXT NOT NULL CHECK (kind IN ('project','person','resource')),
  name        TEXT NOT NULL UNIQUE,
  aliases     TEXT,                -- JSON array：handle、昵称、repo 名等
  attrs       TEXT,                -- JSON：repo/owner/角色/关系状态…（kind 相关的开放字段）
  status      TEXT,                -- active / paused / archived …
  updated_at  TEXT NOT NULL
);

-- 事实层：append-only 观察。永不 UPDATE/DELETE；认知时效 = max(observed_at) 的查询。
CREATE TABLE IF NOT EXISTS observations (
  id          INTEGER PRIMARY KEY,
  entity_id   INTEGER NOT NULL REFERENCES entities(id),
  source      TEXT NOT NULL,       -- 适配器名：github / lark / manual / feedback …
  kind        TEXT NOT NULL,       -- commit / pr / issue / message / okr / reaction / correction …
  content     TEXT NOT NULL,
  url         TEXT,                -- 可回溯到原始事件
  observed_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_obs_entity_time ON observations(entity_id, observed_at);

-- 判断层：co-founder 自己的评价。可被推翻（superseded_by），历史全留。
CREATE TABLE IF NOT EXISTS assessments (
  id            INTEGER PRIMARY KEY,
  entity_id     INTEGER NOT NULL REFERENCES entities(id),
  kind          TEXT NOT NULL,     -- review / pace / risk / alignment / dissent …
  content       TEXT NOT NULL,
  confidence    REAL CHECK (confidence BETWEEN 0 AND 1),
  based_on      TEXT,              -- JSON array of observation ids（判断可溯源，C1/C5 的基础）
  created_at    TEXT NOT NULL,
  superseded_by INTEGER REFERENCES assessments(id)   -- 被证伪/更新 → 指向新判断，不删除
);
CREATE INDEX IF NOT EXISTS idx_ass_entity_time ON assessments(entity_id, created_at);

-- 关系边：人↔项目↔资源
CREATE TABLE IF NOT EXISTS edges (
  src_id  INTEGER NOT NULL REFERENCES entities(id),
  dst_id  INTEGER NOT NULL REFERENCES entities(id),
  rel     TEXT NOT NULL,           -- works_on / owns / invests_in / partners_with …
  attrs   TEXT,
  PRIMARY KEY (src_id, dst_id, rel)
);

-- 感知增量游标（每个适配器一行；staleness 报警查这里的 updated_at）
CREATE TABLE IF NOT EXISTS cursors (
  source     TEXT PRIMARY KEY,
  cursor     TEXT NOT NULL,        -- 适配器自定义：last event id / etag / ISO 时间戳
  updated_at TEXT NOT NULL
);

-- 创始人反馈（校准回路 M1 的最低摩擦入口；也是产品有用性记分卡的数据源）
CREATE TABLE IF NOT EXISTS feedback (
  id            INTEGER PRIMARY KEY,
  assessment_id INTEGER NOT NULL REFERENCES assessments(id),
  verdict       TEXT NOT NULL CHECK (verdict IN ('useful','noise','wrong','changed')),
                -- useful=有用 / noise=废话 / wrong=判断错了 / changed=改变了一个真实决策
  note          TEXT,
  created_at    TEXT NOT NULL
);

-- 信用预算计数（M2：日预算）
CREATE TABLE IF NOT EXISTS budget_ledger (
  day        TEXT NOT NULL,        -- YYYY-MM-DD
  kind       TEXT NOT NULL,        -- substantive_comment …
  count      INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (day, kind)
);

-- 全文检索：external-content FTS5 + 同步触发器（观察与判断都可检索）
CREATE VIRTUAL TABLE IF NOT EXISTS observations_fts USING fts5(
  content, content=observations, content_rowid=id
);
CREATE TRIGGER IF NOT EXISTS obs_ai AFTER INSERT ON observations BEGIN
  INSERT INTO observations_fts(rowid, content) VALUES (new.id, new.content);
END;

CREATE VIRTUAL TABLE IF NOT EXISTS assessments_fts USING fts5(
  content, content=assessments, content_rowid=id
);
CREATE TRIGGER IF NOT EXISTS ass_ai AFTER INSERT ON assessments BEGIN
  INSERT INTO assessments_fts(rowid, content) VALUES (new.id, new.content);
END;
-- 注：observations 为 append-only，不设 UPDATE/DELETE 触发器（schema 层面就不该发生）；
--     assessments 的"推翻"走 superseded_by 新增行，同理不需要。

-- schema 版本（迁移用）
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
INSERT OR REPLACE INTO meta VALUES ('schema_version', '1');
