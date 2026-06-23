# CoderFlow 安装

AI 根据当前操作系统和已安装的 AI 编辑器自行选择对应方式执行。

## 步骤

1. 检测用户使用哪种 AI 编程工具（CodeBuddy / Cursor / Windsurf / 等）打开的本项目

2. 将以下内容复制到当前工具的 skills 目录下，保持子目录结构为 `<工具skills目录>/coderflow/`：
   - CodeBuddy: `~/.codebuddy/skills/coderflow/`
   - Cursor: `~/.cursor/skills/coderflow/`
   - Claude Code: `~/.claude/skills/coderflow/`

   复制内容：
   - `SKILL.md`
   - `roles/` 及所有内容
   - `tools/` 及所有内容
   - `templates/` 及所有内容

3. 询问用户 workspace 存放路径（默认 `D:\CoderflowWorkspace`），创建目录及 `projects/` 子目录

4. 询问用户"想用什么词唤醒 CoderFlow？"（默认 `老司机`）。用户可定义 1-3 个唤醒词，以 `/` 分隔，例如：`老司机/小助手/hi`。确认后将唤醒词写入 workspace 根目录的 `coderflow-config.json`（格式：`{"wake_words": ["老司机", "小助手", "hi"]}`）

5. 将 skill 目录下 `SKILL.md` 中的 `{{WORKSPACE_PATH}}` 替换为用户确认的 workspace 路径

6. 验证：skill 文件已到位，SKILL.md 路径已替换，workspace 目录已创建，coderflow-config.json 已写入，`{{WORKSPACE_PATH}}` 替换已完成

7. 告知用户：安装完成。在AI编辑器打开您的项目，输入"<用户定义的第一个唤醒词> 初始化"即可开始使用
