<div align="center">

# 🚗 MEB EV Cutaway — 3D Automotive Structure & Showcase

**High-resolution Blender 3D cutaway engineering scenes, multi-stage assembly assets, automation scripts, and final edited showcase video for an MEB-platform Electric Vehicle.**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Blender 5.3](https://img.shields.io/badge/Blender-5.3-orange.svg?logo=blender)](https://www.blender.org/)
[![Git LFS](https://img.shields.io/badge/Git%20LFS-Enabled-brightgreen.svg)](https://git-lfs.com/)

[English](./README.md) · [简体中文](./README.zh-CN.md)

</div>

---

## 🌟 Visual Showcase

- 🌟 **Final Edited Video**: [`docs/demo-hero.mp4`](./docs/demo-hero.mp4) *(125.54 MB, tracked via Git LFS)*

<table>
  <tr>
    <td align="center"><img src="./docs/preview-01.png" width="420" alt="MEB EV Phase 2.1 Preview"/><br/><sub><b>High-Res Cutaway (Phase 2.1)</b></sub></td>
    <td align="center"><img src="./docs/preview-02.png" width="420" alt="MEB EV Left View"/><br/><sub><b>Left Profile Cutaway</b></sub></td>
  </tr>
  <tr>
    <td align="center"><img src="./docs/preview-03.png" width="420" alt="MEB EV 2560x1440 Base"/><br/><sub><b>Studio Base Render (2560×1440)</b></sub></td>
    <td align="center"><img src="./docs/preview-04.png" width="420" alt="MEB EV v4.3 Preview"/><br/><sub><b>v4.3 Final Cutaway</b></sub></td>
  </tr>
</table>

---

## ✨ Key Highlights

| Feature | Description |
| :--- | :--- |
| **Complete MEB Architecture** | Includes body-in-white, chassis & battery pack, electric drive, suspension, and interior assemblies. |
| **Production-Ready `.blend` & `.glb`** | Cleanly organized final scenes (`MEB_EV_v5_M4_highres.blend`, `MEB_EV_Structure_cutaway_v4_3_final.blend`, `MEB_EV_Structure.glb`). |
| **Automation & Inspection Scripts** | Python scripts in `scripts/` for procedural modeling, cutaway setup, and scene verification. |
| **Structured Reports** | Detailed part registries (`parts_registry.json`) and stage inspection reports in `reports/`. |

---

## 🚀 Quick Start

```bash
# 1. Make sure Git LFS is installed before cloning
git lfs install

# 2. Clone the repository
git clone https://github.com/huanl-shanhuang/meb-ev-cutaway.git
cd meb-ev-cutaway
```

Open any `.blend` file in `scenes/` with **Blender 5.3+** (or import `scenes/MEB_EV_Structure.glb` into any 3D viewer/engine).

---

## 📁 Project Structure

```text
meb-ev-cutaway/
├── scenes/          # Final Blender (.blend) scenes, GLB export, and textures
├── docs/            # High-res preview renders & final showcase video (demo-hero.mp4)
├── reports/         # Part registries, naming lists, and stage inspection reports
├── scripts/         # Blender Python automation & verification scripts
├── .gitignore
├── LICENSE
├── README.md
└── README.zh-CN.md
```

---

## 📄 License

Distributed under the [MIT License](./LICENSE).
