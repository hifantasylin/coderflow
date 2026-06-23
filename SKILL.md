---
name: coderflow
description: 面向超级个体的标准化开发工作流。Code/Analyze/Clarify 三模式，状态机硬约束，审查官逐项对账。
---

# CoderFlow

过程约束靠状态机，结果约束靠审查官逐项对账。code（改代码）、analyze（只分析）、clarify（梳理）三模式，产出物都是文档，文档后过硬卡点。工具链按项目探测，零硬编码。

**领域边界**：涉及本地项目代码阅读/分析的，必须走本 skill 的 Code/Analyze 流程 + investigator.md。联网查外部资料不在此限。

## 路由表

```
用户输入 → 意图检测:
  修/改/加/bug/fix/crash/不工作/实现/开发/新增/feat/优化/重构
    → 若有明确 task ID → Code 模式
    → 无 ID → 读 projects.md 确定项目，扫 proposals/ 找关联方案，找不到则退回 Analyze
  分析/排查/看流程/定位/调研 + 无修改意图 → analyze 模式
  梳理/整理思路/有个想法/不太成熟/方案 → clarify 模式
  意图模糊 → 追问"是想修 Bug/加功能，还是只分析了解？"
  唤醒词命中 → 唤醒机制（最高优先级，跳过路由）
```

## 老司机唤醒

触发词命中后输出状态面板，加载项目状态。

子命令：`继续 <id>` · `切换 <id>` · `初始化 <id>` · `创建 <id>` · `pending` · `周报` · `+ <需求描述>` · `梳理 <想法>`

## 任务标识

格式：`<projectId>-<类型><序号>-<简短描述>`。类型：B=Bugfix F=Feature R=Refactor A=Analysis。

## 项目初始化

已有项目：探测类型 → 编译/部署/Lint命令 → project.json。新项目：选类型→脚手架→git init→project.json。见 `tools/toolchain-index.md`。

## Code 模式

**定位**：实施方案进行编码。前提：proposal 已存在并审批。

| S | 角色 | 关键产出 | 卡点 |
|---|------|----------|------|
| 1 | 程序员 `roles/coder.md` | 拆任务 → 编码 → 编译部署 | |
| 2 | 审查官 `roles/code-reviewer.md` | 偏离裁决·完成度对账 → 用户确认 commit | **硬** |

## Analyze 模式

**定位**：只分析，不改代码。

| S | 角色 | 关键产出 | 卡点 |
|---|------|----------|------|
| 1 | 分析师 `roles/investigator.md` | 定位·建模·结论 | |
| 2 | 审查官 `roles/proposal-reviewer.md` | 审查分析报告 → 用户批准 | **硬** |
| 3 | 分析师 `roles/investigator.md` | 归档·规则优化 | |

## Clarify 模式

**定位**：模糊想法梳理成可执行方案。

| S | 角色 | 关键产出 | 卡点 |
|---|------|----------|------|
| 1 | 引导官 `roles/clarifier.md` | 提问收敛需求 | |
| 2 | 引导官 `roles/clarifier.md` | 方案文档 | |
| 3 | 审查官 `roles/proposal-reviewer.md` | 审查方案 → 用户确认 | **硬** |
| → | — | 审批通过后执行 `stage <id> analyze` 切入 | |

## 上下文交接

硬卡点处写 `context/<taskId>-handoff.md`，记录当前阶段、已完成项、下一步。`继续 <id>` 从断点恢复。

## 状态机

状态机硬约束 Stage 切换，进入时输出角色文件路径。Code 入口有守卫检查 proposal，失败则阻塞。

```bash
python3 tools/task_state.py stage <id> <state>
python3 tools/task_state.py approve <id> <stage>
python3 tools/task_state.py status <id>
python3 tools/task_state.py check-entry <id> <stage>
```

## 工作空间

路径：`{{WORKSPACE_PATH}}`。所有文档中 `workspace/` 前缀均指此目录。结构见 `tools/workspace-model.md`。

## Key Rules

1. 工作空间目录不存在 → 拒绝操作，提示用户先初始化安装
2. 所有回复以 🤖 开头表明身份
3. Code 入口前提：proposal 文件已存在
4. 硬卡点必须用户独立确认，不可合并、不可跳过
5. 程序员不自审偏离，审查官发现并裁决
6. Commit 前展示提交计划，用户确认后 commit
7. 工具链从 project.json 读取，不存在时询问
8. Prefer `replace_in_file` · Always read before editing
