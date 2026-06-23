#!/usr/bin/env python3
"""
CoderFlow task state machine — hard-constraint stage transitions.

Design principle:
  "约束靠代码，方向靠 prompt" — transitions enforced here, behaviour in roles/*.md

Usage:
  python3 tools/task_state.py stage    <taskId> <newState>
  python3 tools/task_state.py approve  <taskId> <stageName>
  python3 tools/task_state.py reject   <taskId> <stageName>
  python3 tools/task_state.py status   <taskId>
  python3 tools/task_state.py transitions [<stage>]
  python3 tools/task_state.py check-entry <taskId> <stage>

Workspace path: auto-detect from skill install.
"""

import json, os, re, sys
from enum import Enum
from pathlib import Path
from typing import Optional

# ── Workspace path detection ──
def _detect_workspace() -> Path:
    skill_md = Path.home() / ".codebuddy" / "skills" / "coderflow" / "SKILL.md"
    if skill_md.exists():
        text = skill_md.read_text(encoding="utf-8")
        for line in text.split("\n"):
            if "E:\\CoderflowWorkspace" in line:
                return Path("E:\\CoderflowWorkspace")
    return Path.home() / ".codebuddy" / "workspace"

WORKSPACE = _detect_workspace()
STATE_DIR = WORKSPACE / "states"
STATE_DIR.mkdir(parents=True, exist_ok=True)
PROJECTS_DIR = WORKSPACE / "projects"

# ══════════════════════════════════════════════════════════
#  State definitions — 7 stages
# ══════════════════════════════════════════════════════════

class Stage(Enum):
    Clarify   = "clarify"
    Proposal  = "proposal"
    Review    = "review"
    Analyze   = "analyze"
    Code      = "code"
    Commit    = "commit"
    Archive   = "archive"
    Cancelled = "cancelled"

TERMINAL_STATES = {Stage.Archive, Stage.Cancelled}

STATE_TRANSITIONS = {
    Stage.Clarify:   {Stage.Proposal, Stage.Cancelled},
    Stage.Proposal:  {Stage.Review, Stage.Cancelled},
    Stage.Review:    {Stage.Analyze, Stage.Code, Stage.Archive, Stage.Cancelled},
    Stage.Analyze:   {Stage.Review, Stage.Cancelled},
    Stage.Code:      {Stage.Commit, Stage.Analyze, Stage.Cancelled},
    Stage.Commit:    {Stage.Cancelled},
    Stage.Archive:   set(),
    Stage.Cancelled: set(),
}

HARD_CHECKPOINTS = {Stage.Review, Stage.Commit}

CHECKPOINT_LABELS = {
    Stage.Review: "方案审批",
    Stage.Commit: "提交确认",
}

STATE_ROLE_MAP = {
    Stage.Clarify:  "roles/clarifier.md",
    Stage.Proposal: "roles/clarifier.md",
    Stage.Review:   "roles/proposal-reviewer.md",
    Stage.Analyze:  "roles/investigator.md",
    Stage.Code:     "roles/coder.md",
    Stage.Commit:   "roles/code-reviewer.md",
    Stage.Archive:  "roles/reflector.md",
}

WORKFLOW_TYPES = {
    "code":    {"label": "Code",    "path": [Stage.Code, Stage.Commit]},
    "analyze": {"label": "Analyze", "path": [Stage.Analyze, Stage.Review, Stage.Archive]},
    "clarify": {"label": "Clarify", "path": [Stage.Clarify, Stage.Proposal, Stage.Review]},
}

# ══════════════════════════════════════════════════════════
#  Entry guards
# ══════════════════════════════════════════════════════════

def _project_id_from_task(task_id: str) -> str:
    m = re.search(r'-[BFAR]\d{2}-', task_id)
    if m:
        return task_id[:m.start()]
    return task_id.split("-")[0]

def check_entry_guard(task_id: str, stage: Stage) -> tuple[bool, str]:
    if stage == Stage.Code:
        return _guard_code_entry(task_id)
    return True, ""

def _guard_code_entry(task_id: str) -> tuple[bool, str]:
    project_id = _project_id_from_task(task_id)
    proposal_path = PROJECTS_DIR / project_id / "proposals" / f"{task_id}.md"
    if not proposal_path.exists():
        return False, (
            f"[BLOCKED] 缺少方案文件: {proposal_path}\n"
            f"   Code 模式需要先完成 Analyze 阶段生成方案文档"
        )
    state = load_state(task_id)
    if state is None:
        return False, (
            f"[BLOCKED] 任务 {task_id} 尚未创建状态"
        )
    current = Stage(state["stage"]) if state["stage"] else None
    approved = state.get("checkpoints", {}).get("review_approved", False)
    if current and current != Stage.Review:
        return False, (
            f"[BLOCKED] 当前阶段为 {current.value}，进入 Code 需要先通过 Review 审批"
        )
    if current == Stage.Review and not approved:
        return False, (
            f"[BLOCKED] Review 硬卡点尚未批准\n"
            f"   请先: task_state.py approve {task_id} review"
        )
    return True, ""

# ══════════════════════════════════════════════════════════
#  Core logic
# ══════════════════════════════════════════════════════════

def load_state(task_id: str) -> Optional[dict]:
    path = STATE_DIR / f"{task_id}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))

def save_state(task_id: str, state: dict):
    path = STATE_DIR / f"{task_id}.json"
    path.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")

def validate_transition(old_stage: Stage, new_stage: Stage) -> bool:
    return new_stage in STATE_TRANSITIONS.get(old_stage, set())

def cmd_stage(task_id: str, new_stage_str: str, metadata: dict = None):
    new_stage = Stage(new_stage_str)

    passed, err_msg = check_entry_guard(task_id, new_stage)
    if not passed:
        print(err_msg)
        sys.exit(1)

    state = load_state(task_id)
    if state is None:
        state = {"task_id": task_id, "stage": None, "workflow": None,
                 "checkpoints": {}, "created_at": "", "updated_at": ""}

    old_stage = Stage(state["stage"]) if state["stage"] else None

    if old_stage is not None and not validate_transition(old_stage, new_stage):
        allowed = STATE_TRANSITIONS.get(old_stage, set())
        print(f"[FAIL] {old_stage.value} -> {new_stage.value}")
        print(f"   允许: {[s.value for s in allowed]}")
        sys.exit(1)

    # 离开硬卡点需审批
    if old_stage is not None and old_stage in HARD_CHECKPOINTS:
        cp_key = f"{old_stage.value}_approved"
        if not state.get("checkpoints", {}).get(cp_key, False):
            print(f"[BLOCKED] {old_stage.value} 是硬卡点，离开需审批")
            print(f"   请先: task_state.py approve {task_id} {old_stage.value}")
            sys.exit(1)

    now = __import__("datetime").datetime.now().isoformat()
    state["stage"] = new_stage.value
    state["updated_at"] = now
    if state["created_at"] == "":
        state["created_at"] = now
    if metadata:
        state.setdefault("history", []).append(
            {"stage": new_stage.value, "time": now, "meta": metadata})

    save_state(task_id, state)
    role = STATE_ROLE_MAP.get(new_stage, "")
    print(f"[OK] {task_id}: {old_stage.value if old_stage else 'N/A'} -> {new_stage.value}")
    print(f"   角色文件: {role}")

    if new_stage in HARD_CHECKPOINTS:
        print(f"[PAUSE] 硬卡点: {CHECKPOINT_LABELS.get(new_stage, new_stage.value)} -- 等待用户确认")

def cmd_approve(task_id: str, stage_name: str):
    state = load_state(task_id)
    if state is None:
        print(f"[FAIL] 任务 {task_id} 不存在")
        sys.exit(1)
    try:
        stage = Stage(stage_name)
    except ValueError:
        print(f"[FAIL] 无效阶段: {stage_name}")
        sys.exit(1)
    cp_key = f"{stage_name}_approved"
    state.setdefault("checkpoints", {})[cp_key] = True
    state["updated_at"] = __import__("datetime").datetime.now().isoformat()
    save_state(task_id, state)
    print(f"[OK] {task_id}: {stage_name} 卡点已批准")

def cmd_reject(task_id: str, stage_name: str):
    state = load_state(task_id)
    if state is None:
        print(f"[FAIL] 任务 {task_id} 不存在")
        sys.exit(1)
    cp_key = f"{stage_name}_approved"
    state["checkpoints"][cp_key] = False
    state["updated_at"] = __import__("datetime").datetime.now().isoformat()
    save_state(task_id, state)
    print(f"[REJECTED] {task_id}: {stage_name} 卡点被驳回")

def cmd_status(task_id: str):
    state = load_state(task_id)
    if state is None:
        print(f"任务 {task_id} 不存在")
        return
    stage = Stage(state["stage"]) if state["stage"] else None
    print(f"  task_id:      {task_id}")
    print(f"  stage:        {stage.value if stage else 'N/A'}")
    print(f"  workflow:     {state.get('workflow', 'N/A')}")
    print(f"  checkpoints:  {state.get('checkpoints', {})}")
    print(f"  updated:      {state.get('updated_at', 'N/A')}")

def cmd_transitions(from_stage: str = None):
    if from_stage:
        try:
            s = Stage(from_stage)
        except ValueError:
            print(f"未知阶段: {from_stage}")
            sys.exit(1)
        allowed = STATE_TRANSITIONS.get(s, set())
        print(f"{s.value} -> {[a.value for a in allowed]}")
    else:
        for s, targets in STATE_TRANSITIONS.items():
            label = f" [{CHECKPOINT_LABELS[s]}]" if s in HARD_CHECKPOINTS else ""
            print(f"  {s.value}{label}")
            print(f"    -> {[t.value for t in targets] if targets else '终态'}")

def cmd_check_entry(task_id: str, stage_str: str):
    try:
        stage = Stage(stage_str)
    except ValueError:
        print(f"[FAIL] 无效阶段: {stage_str}")
        sys.exit(1)
    passed, msg = check_entry_guard(task_id, stage)
    if passed:
        print(f"[OK] {task_id} 可以进入 {stage.value}")
    else:
        print(msg)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: task_state.py <stage|approve|reject|status|transitions|check-entry> ...")
        sys.exit(1)
    cmd = sys.argv[1]
    if cmd == "stage" and len(sys.argv) >= 4:
        cmd_stage(sys.argv[2], sys.argv[3])
    elif cmd == "approve" and len(sys.argv) >= 4:
        cmd_approve(sys.argv[2], sys.argv[3])
    elif cmd == "reject" and len(sys.argv) >= 4:
        cmd_reject(sys.argv[2], sys.argv[3])
    elif cmd == "status" and len(sys.argv) >= 3:
        cmd_status(sys.argv[2])
    elif cmd == "transitions":
        cmd_transitions(sys.argv[2] if len(sys.argv) > 2 else None)
    elif cmd == "check-entry" and len(sys.argv) >= 4:
        cmd_check_entry(sys.argv[2], sys.argv[3])
    else:
        print(f"Unknown command: {cmd}")
        print("Commands: stage <id> <state> | approve <id> <stage> | "
              "reject <id> <stage> | status <id> | transitions | check-entry <id> <stage>")
        sys.exit(1)
