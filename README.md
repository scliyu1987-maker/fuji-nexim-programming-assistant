# FUJI Nexim Programming Assistant | FUJI Nexim 离线编程助手

> **Development preview / 开发测试阶段** · R1.5.7 TEST · Not production-ready / 尚未达到生产验证条件

## 项目简介

面向 SMT 工程师的离线编程辅助工具，目标是减少从 CAD、Gerber、BOM 和原生程序资料整理到贴装程序准备的重复操作。我们正在探索与 FUJI NEXIM 工作流程的兼容性；本项目是独立开发项目，并非 FUJI 官方产品。

### 当前开发进度

- 资料导入：CAD、Gerber、BOM（主料与 AVL 替代料）及原生 JOB 的辅助解析。
- 图形工作台：坐标与焊盘叠图、自动对齐候选、旋转镜像、工程师手动调整及 Mark 管理。
- 拼板辅助：子板独立标识、横向或竖向 Z 字编号、子板坐标及 Mark 复制。
- 工程资源库：料号、外形、贴装头、吸嘴、飞达及产线配置等辅助维护。
- 测试版：Windows x64 离线安装、中文 / English / Tiếng Việt 界面。
- JOB 兼容性验证：一个诊断文件已能导入 NEXIM，但坐标、Mark 等关键内容未显示；后续 TOP 拼板诊断文件仍待实际验证。**不用于现场生产。**

### 后续方向

完善 JOB 数据完整性和关联校验、进一步简化向导、提高大拼板响应性能，并通过真实设备软件中的导入、核对和工程师评审验证。当前核心开发暂缓，等待下一步验证安排。

## Project overview

An independent offline programming assistant for SMT engineers, designed to simplify preparation of CAD, Gerber, BOM and native program data. Compatibility with workflows involving FUJI NEXIM is under investigation. This is not an official FUJI product.

### Development progress

- Data preparation: CAD, Gerber, BOM and AVL handling, and auxiliary parsing of native JOB files.
- Visual workbench: placement-to-pad overlay, alignment candidates, rotation, reflection, manual adjustment and Mark management.
- Panel preparation: board-aware identities, horizontal or vertical Z-order numbering and board/Mark duplication.
- Engineering libraries: part, package, placement-head, nozzle, feeder and production-line configuration maintenance.
- Test build: offline Windows x64 installation, with Chinese, English and Vietnamese UI options.
- JOB validation: a diagnostic file imported into NEXIM, but key content such as placements and Marks did not display. A subsequent TOP panel diagnostic awaits real-system verification. **Not for production use.**

### Roadmap

Improve data integrity and association checks, simplify the workflow, improve large-panel responsiveness, and validate in the target equipment software with engineer review. Core development is currently paused pending the next validation stage.

## 界面预览 / Interface previews

以下为 R1.5.7 源码在隔离的 Qt 开发测试环境中实际渲染的界面截图，使用项目自带的虚构 2×2 拼板、坐标、Gerber、BOM 和 Mark 数据。不是客户产品，也不是 Windows/NEXIM 现场验收截图。

The following screenshots are genuine R1.5.7 interface renders in an isolated Qt development-test environment using entirely synthetic panel, CAD, Gerber, BOM and Mark data. They are not customer product data or evidence of Windows/NEXIM production acceptance.

**编程工作台 / Programming workbench**

![Synthetic workbench, R1.5.7](docs/images/workbench.png)

**BOM 与 AVL 替代料 / BOM and AVL review**

![Synthetic BOM and AVL review, R1.5.7](docs/images/bom-avl.png)

**Mark 审核 / Mark review**

![Synthetic Mark review, R1.5.7](docs/images/mark-review.png)

### 开发日志 / Development log

[2026-12-30：R1.5.7 界面与模拟资料复核 / Interface and synthetic-data review](docs/2026-12-30-development-log.md)

## 非核心示例 / Non-core examples

[CSV 坐标与 BOM 校验 示例 / CSV placement and BOM validation example](examples/csv-validation/README.md) — 独立编写的通用只读 Python 工具，含合成测试数据及 25 项测试；不包含真实 JOB 逻辑或生产文件。 Standalone read-only Python example with synthetic fixtures and 25 tests; no native JOB logic or production files.

## Project status / 项目状态

This repository contains public documentation, development updates and selected non-core educational examples only. Core application source, installers, production data, native JOB files and proprietary third-party material remain private. No license to the core application is granted; this is not a production or official FUJI software release.

本仓库仅公开项目介绍、开发进展及独立非核心教学示例。核心源码、安装包、生产资料、原生 JOB 文件与第三方专有资料仍保持私有，不代表软件已开源、获得 FUJI 官方授权或已通过生产验证。

[SMT-TechShare 技术讨论 / Project development discussion](https://www.smt-techshare.com/forum/nexim-offline-programming-development.html)

持续开发中，敬请期待。 / Further updates will follow.
