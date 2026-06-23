# CoderFlow 工作空间模型

```
workspace/
├── coderflow-config.json     # 唤醒词等配置
├── projects.md               # 项目登记簿
├── states/                   # 状态机 JSON（内部）
└── projects/<projectId>/
    ├── project.json           # 工具链 + 项目摘要
    ├── task-tracker.md        # 活跃任务跟踪
    ├── pending-issues.md      # 待处理问题
    ├── proposals/             # 方案文档（做什么，只读不改）
    ├── tasks/                 # 任务拆解表（怎么做）
    ├── docs/                  # 分析报告 / 调试记录
    ├── context/               # 上下文交接
    ├── cache/                 # 模块文件缓存
    └── archive/               # 已完成归档
        ├── index.md
        └── YYYY-MM/
```
