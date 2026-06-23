# Android 工具链（参考模板）

实际命令在项目初始化时探测并写入 project.json 的 toolchain 字段。

## 常见编译命令

```
./gradlew :app:assembleDebug --no-daemon
```
优先使用项目根目录的 gradlew wrapper。

## 常见部署命令

```
adb install -r app/build/outputs/apk/debug/app-debug.apk
```
部署前先 `adb devices` 确认设备连接。

## 常见 Lint 命令

```
./gradlew lint
./gradlew detekt
```

## 常见调试命令

```
adb logcat | grep -i <packageName>
```

## 特殊约束

- 检查 gradle.properties 中是否有 org.gradle.java.home 指定 JDK 路径
- 确保 JAVA_HOME 与项目要求版本一致
