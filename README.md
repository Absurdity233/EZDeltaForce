# EZDeltaForce

> 三角洲行动交易行辅助工具 — 在 [DeltaForceMarketBot](https://github.com/XiaoGu-G2020/DeltaForceMarketBot) 基础上重构

## 主要改进

- **分层架构**：vision / strategy / input / core / gui 解耦，单测覆盖决策逻辑
- **策略模式**：Normal / Key / HalfCoin 三种购买模式独立实现，新增模式无需改主循环
- **配置持久化**：参数自动保存到 `%APPDATA%/EZDeltaForce/config.json`
- **结构化日志**：滚动文件 + 控制台双输出，错误可回溯
- **Dry-run 模式**：只决策不点击，便于调试
- **PySide6**：替代不再积极维护的 PyQt5
- **类型注解 + Pydantic**：配置模型有 schema 校验

## 安装

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## 运行

```bash
python -m ezdf
```

工具需要管理员权限（用于读取游戏窗口截图）；启动时会自动请求 UAC 提权。

## 使用流程

1. 启动后等待 "初始化完成" 日志（首次启动会下载 OCR 模型，约 50MB）
2. 在 GUI 中填写理想价格、最高价格、循环间隔（推荐 150ms）
3. 切换到游戏内商店页面，鼠标悬停在目标物品上
4. 按 `F8` 启动循环，`F9` 停止

## 购买策略

| 模式 | 触发条件 | 动作 |
|---|---|---|
| **Normal** | 底价 > 最高价 | 免费刷新（退出再进） |
| | 底价 > 理想价 | 买 31 发（付费刷新） |
| | 底价 ≤ 理想价 | 买 200 发 |
| **Key（钥匙卡）** | 底价 > 理想价 | 免费刷新 |
| | 底价 ≤ 理想价 | 买 1 次，达目标次数后停止 |
| **HalfCoin** | 同 Normal，但底价由哈夫币余额差值反推（适用于价格柱被隐藏） | |

## 开发

```bash
pip install -r requirements-dev.txt
pytest
```

## 屏幕分辨率

默认坐标 profile 基于 2560×1440。其他分辨率需在 GUI 的 "坐标 profile" 中调整，
或编辑 `%APPDATA%/EZDeltaForce/config.json` 的 `layout` 字段。

## 免责声明

仅供学习研究使用。使用第三方工具可能违反《三角洲行动》服务协议，存在账号被封风险。
使用者自行承担一切后果。

## 致谢

- [XiaoGu-G2020/DeltaForceMarketBot](https://github.com/XiaoGu-G2020/DeltaForceMarketBot) — 原始实现与思路
- [sheldon1998/DeltaForceKeyBot](https://github.com/sheldon1998/DeltaForceKeyBot) — 早期参考
