# Python 后端工具链

## 安装依赖
```
pip install -e .
```
或 `poetry install`

## 编译检查
Python 无编译步骤，使用静态检查替代：
```
ruff check .
mypy .
```

## 部署
```
systemctl restart <serviceName>
```
或 `pm2 restart <appName>`（如果用 PM2）

## 测试
```
pytest
```
