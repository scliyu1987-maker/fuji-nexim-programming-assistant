# 2026-12-30 | R1.5.7 开发记录 / Development log

**开发测试阶段 / Development preview — 非生产软件 / Not production-ready**

## 中文

今天对现有 R1.5.7 版本进行公开文档整理，未修改核心软件，也未发布新的安装包。为避免泄露生产资料，使用项目自身生成的虚构 2×2 拼板样本进行界面复核。

### 本次实际验证
- Qt 开发环境运行现有版本的自检：成功载入 103 条 CAD 记录（含基准点）、7 行 BOM，生成 19 个待审核 Mark 候选，并构建 401 个图形场景对象。
- 5 个资料选择按钮和 5 个清空按钮的已有自检通过。
- 记录了实际工作台、BOM/AVL 关联表，以及 Mark 待审核界面。样本中的物料编号、位号、坐标、板尺寸均为虚构示例，不能用于生产。
- 这些检查不表示 NEXIM 的 JOB 数据兼容性已验证，也不表示 Windows 实机验收通过。

### 已知限制与后续验证
1. 某诊断 JOB 曾成功导入目标软件，但坐标、Mark 等关键数据没有显示；另一个 TOP 整拼板诊断版本仍需现场验证。
2. JOB 数据关联、子板位号及物料映射、元件和资源信息完整性必须逐项核对，不能仅凭“可以打开”判定成功。
3. 大拼板响应速度及工程师工作流程仍需持续优化；核心开发暂缓，等下一次验证安排后再继续。

## English

This update documents the existing R1.5.7 build; no core software was changed and no installer was released. Interface review uses the project's own generated fictional 2×2 panel, with no production data.

### Verified in this review
- The existing Qt development self-test loaded 103 CAD records (including reference marks), 7 BOM rows, 19 proposed Marks for engineer review and 401 rendered scene objects.
- Existing interaction checks passed for five file selectors and five clear controls.
- Actual interface views of the workbench, BOM/AVL association table and pending Mark review were captured. All part identities, coordinates and board geometry in these views are synthetic demonstration data.
- These tests do not establish JOB compatibility with NEXIM or successful Windows field acceptance.

### Limitations and next verification steps
1. A diagnostic JOB imported into the target software, but key placement and Mark data did not display. A later TOP panel diagnostic awaits field verification.
2. JOB linkage, board-aware reference identities, materials and resource integrity require explicit field validation; opening the file alone is insufficient.
3. Large-panel responsiveness and engineer workflow remain improvement areas. Core development is paused pending the next validation arrangement.

The public repository contains only project documentation and synthetic screenshots. The core software, installers, native programs, production data and third-party materials remain private.

[Back to overview / 返回项目主页](../README.md)
