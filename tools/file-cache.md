# 模块级文件缓存

每次 Stage 1 分析时，读过的文件自动缓存。缓存按模块分文件，永久保留，AI 按需增删改查。使用 mtime 验证文件是否变化。

## 存储结构

```
workspace/projects/<projectId>/cache/
├── auth.json              ← 模块 auth 的文件缓存
├── dashboard.json         ← 模块 dashboard 的文件缓存
└── settings.json          ← 模块 settings 的文件缓存
```

模块名从文件路径推导（`app/auth/LoginViewModel.kt` → `auth.json`），无需额外索引。

## 模块缓存文件格式

按 `templates/cache-module.json` 模板创建。

## 使用规则

### 查缓存

1. 需要了解某个文件 → 按文件路径推导所属模块 → 读 `cache/<module>.json`
2. 对比文件当前 mtime 和缓存中的 mtime
   - **mtime 相同** → 文件未被编辑过，直接用 summary + key_symbols + depends_on，不读原文
   - **mtime 不同** → 文件已被修改，读取原文
   - **缓存无记录** → 读原文，创建新条目

### 写缓存

1. 本次分析读过的文件更新到对应模块缓存
2. mtime = 文件的 Unix 时间戳
3. summary = 文件功能的一句话摘要 + 关键逻辑
4. key_symbols = 类名、函数名等关键符号
5. depends_on = 仅文件名，不含路径
### 清旧

分析结束后，对本次涉及的模块缓存，检查源文件是否仍在磁盘上。不存在的条目从缓存中删除。

### 新模块

遇到缓存中不存在的模块，创建 `<module>.json`。

## 初始化时

初始化时 cache/ 目录为空。第一次 Stage 1 读多少写多少，缓存随项目成长持续积累。
