# React 前端工具链

## 编译
```
npm run build
```
开发模式：
```
npm run dev
```

## 部署
本地开发：浏览器刷新即可。
远程部署：根据项目配置执行 `rsync` 或 `scp`。

## Lint
```
npx eslint .
npx prettier --check .
```

## 测试
```
npx jest --passWithNoTests
```
或 `npm test`
