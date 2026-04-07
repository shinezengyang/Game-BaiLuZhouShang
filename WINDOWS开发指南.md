# Windows 开发指南

## 快速开始（3步走）

### 第 1 步：安装 Python
- 访问 https://www.python.org/downloads/
- 下载 Python 3.10+（安装时勾选 "Add to PATH"）

### 第 2 步：配置环境
双击运行：
```
setup_windows.bat
```
这个脚本会自动：
- ✅ 创建虚拟环境
- ✅ 安装依赖（使用清华镜像，速度快）
- ✅ 测试运行程序

### 第 3 步：使用程序

#### 方式 A：直接运行（开发测试）
双击 `run.bat`

#### 方式 B：打包成 exe（给其他人用）
双击 `build_exe.bat`

打包完成后，在 `dist/股票监测.exe` 找到可执行文件。

---

## 项目文件说明

| 文件 | 说明 |
|------|------|
| `stock_monitor.py` | 主程序代码 |
| `requirements.txt` | Python 依赖列表 |
| `setup_windows.bat` | 一键环境配置 |
| `run.bat` | 快速运行程序 |
| `build_exe.bat` | 打包成 exe |
| `update_deps.bat` | 更新依赖 |

---

## 常见问题

### Q: 双击 .bat 文件闪退？
**解决：** 先打开 cmd，把 .bat 文件拖到 cmd 窗口里回车运行，看错误信息。

### Q: 提示 "pip 不是内部命令"？
**解决：** Python 安装时没勾选 "Add to PATH"。重新安装 Python，勾选那个选项。

### Q: 安装依赖很慢？
**解决：** setup_windows.bat 已经使用了清华镜像，应该很快。如果还慢，检查网络或手动换源：
```bash
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
```

### Q: 打包后的 exe 被杀毒软件报毒？
**解决：** PyInstaller 打包的程序有时会被误报。添加信任或换用其他打包工具如 nuitka。

---

## 开发流程

```
1. 修改 stock_monitor.py
2. 双击 run.bat 测试
3. 满意后运行 build_exe.bat 打包
4. 把 dist/股票监测.exe 发给朋友使用
```

---

## 接下来要加的功能

- [ ] 多股票列表监控
- [ ] 价格预警提醒
- [ ] 历史走势图
- [ ] 自选股保存
- [ ] 迷你悬浮窗

需要哪个功能告诉我！
