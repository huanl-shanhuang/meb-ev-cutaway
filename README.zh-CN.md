<div align="center">

# 🚗 MEB EV Cutaway — 纯电汽车结构剖切 3D 工程与成片展示

**基于 MEB 纯电平台的 Blender 高精度结构剖切 3D 工程文件、自动化脚本、结构清单与最终剪辑成片。**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Blender 5.3](https://img.shields.io/badge/Blender-5.3-orange.svg?logo=blender)](https://www.blender.org/)
[![Git LFS](https://img.shields.io/badge/Git%20LFS-Enabled-brightgreen.svg)](https://git-lfs.com/)

[English](./README.md) · [简体中文](./README.zh-CN.md)

</div>

---

## 🌟 视觉展示

- 🌟 **最终剪辑成片**：[`docs/demo-hero.mp4`](./docs/demo-hero.mp4) *（125.54 MB，通过 Git LFS 托管）*

<table>
  <tr>
    <td align="center"><img src="./docs/preview-01.png" width="420" alt="MEB EV Phase 2.1 Preview"/><br/><sub><b>高精度剖切预览 (Phase 2.1)</b></sub></td>
    <td align="center"><img src="./docs/preview-02.png" width="420" alt="MEB EV Left View"/><br/><sub><b>左侧剖切视角</b></sub></td>
  </tr>
  <tr>
    <td align="center"><img src="./docs/preview-03.png" width="420" alt="MEB EV 2560x1440 Base"/><br/><sub><b>棚拍基础渲染 (2560×1440)</b></sub></td>
    <td align="center"><img src="./docs/preview-04.png" width="420" alt="MEB EV v4.3 Preview"/><br/><sub><b>v4.3 最终剖切效果</b></sub></td>
  </tr>
</table>

---

## ✨ 核心亮点

| 特性 | 说明 |
| :--- | :--- |
| **完整 MEB 整车结构** | 涵盖白车身、底盘与动力电池包、电驱系统、悬架及内饰总成。 |
| **即开即用工程与模型** | 收录 `MEB_EV_v5_M4_highres.blend`、`MEB_EV_Structure_cutaway_v4_3_final.blend` 与 `MEB_EV_Structure.glb`。 |
| **自动化与探针脚本** | `scripts/` 目录包含程序化建模、剖切设置与场景校验 Python 脚本。 |
| **完整结构清单与报告** | `reports/` 目录提供部件注册表（`parts_registry.json`）与各阶段验收报告。 |

---

## 🚀 30 秒极速上手

```bash
# 1. 克隆前确保已安装 Git LFS
git lfs install

# 2. 克隆仓库
git clone https://github.com/huanl-shanhuang/meb-ev-cutaway.git
cd meb-ev-cutaway
```

使用 **Blender 5.3+** 打开 `scenes/` 目录下的任意 `.blend` 工程文件，或直接将 `scenes/MEB_EV_Structure.glb` 导入任意 3D 查看器/引擎。

---

## 📁 项目结构

```text
meb-ev-cutaway/
├── scenes/          # 最终 Blender (.blend) 工程、GLB 导出模型与贴图
├── docs/            # 高清预览图与最终剪辑成片 (demo-hero.mp4)
├── reports/         # 部件清单、命名表与阶段验收报告
├── scripts/         # Blender Python 自动化与校验脚本
├── .gitignore
├── LICENSE
├── README.md
└── README.zh-CN.md
```

---

## 📄 开源协议

本项目基于 [MIT License](./LICENSE) 开源。
