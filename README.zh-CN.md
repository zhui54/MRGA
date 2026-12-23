# MRGA：基于空闲时隙分配的乘法器复用

MRGA（Multiplier Reuse via Gap Allocation）将渲染器中乘法器的空闲时隙分配给独立的后台任务，保持像素输出节拍不变。

## 实验数据与离线复算

在本目录使用 Python 3.10 或更高版本运行 `python -B reproduce.py`，无需联网或开发板。正常结果见 [expected.txt](expected.txt)。如需绘图，可安装 `python -m pip install -r requirements.txt` 后运行 `python -B plot.py`，四张图保存在 output 目录。

- 可复算 10 组几何场景的拟合交点、42 组布局布线记录的时序通过数、消融时序、仿真吞吐量、实板计数、整板功耗和能效。
- 可独立运行 1,000 个测试点的定点旋转舍入实验，并与存档结果对比。
- 签名和像素哈希仅核对存档值。报告的 63,274,440 笔是历史检查计数之和，脚本不会重新执行这些硬件乘法。
- 硬件实现未公开。本包无法重新综合、运行 RTL 仿真或形式化证明，也无法在开发板上重新测量。设备输入功耗仅有每种状态三次人工读数，不能据此推断能效优势。

字段及方法见 [METHODS.md](METHODS.md)。

## 源码发布计划

审稿期间，本仓库提供选定的实验数据与离线分析工具，FPGA 实现暂不公开。配套论文正式录用后，我们将在本仓库按 MITNC-1.0 许可公开完整的 MRGA 源码，包括 RTL、仿真测试平台、验证脚本和构建说明。对于无权再分发的第三方组件，我们会另行列出依赖及获取方法。

## 许可证

本次发布的文件采用 [MIT + NO CLAUDE 许可证（MITNC-1.0）](LICENSE)。该许可排除 Anthropic 及条款中定义的其他主体，授权范围不包括尚未发布的硬件实现。完整条款请查阅 [LICENSE](LICENSE)。

SPDX-License-Identifier: LicenseRef-MITNC-1.0
