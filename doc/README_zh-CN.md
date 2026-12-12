<div align="center">

# 🎮 MiniWorldPkgUnpacker

**迷你世界（Mini World）安卓客户端 `.pkg` 资源包解包与纹理转换工具 —— 自研 "Rainbow" 引擎容器格式的逆向实现。**

[![MiniWorldPkgUnpacker](https://img.shields.io/badge/MiniWorldPkgUnpacker-MWPU-orange.svg)](https://github.com/functy23/MiniWorldPkgUnpacker)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Top Language](https://img.shields.io/github/languages/top/functy23/MiniWorldPkgUnpacker?style=flat)](https://github.com/functy23/MiniWorldPkgUnpacker)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)](https://github.com/functy23/MiniWorldPkgUnpacker)

[![CI](https://img.shields.io/github/actions/workflow/status/functy23/MiniWorldPkgUnpacker/ci.yml?branch=main&label=CI&logo=githubactions&logoColor=white)](https://github.com/functy23/MiniWorldPkgUnpacker/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?logo=opensourceinitiative&logoColor=white)](https://opensource.org/licenses/MIT)

[![Downloads](https://img.shields.io/github/downloads/functy23/MiniWorldPkgUnpacker/total?label=Downloads&logo=github)](https://github.com/functy23/MiniWorldPkgUnpacker/releases)
[![Stars](https://img.shields.io/github/stars/functy23/MiniWorldPkgUnpacker?style=flat&logo=github)](https://github.com/functy23/MiniWorldPkgUnpacker/stargazers)
[![Repo Size](https://img.shields.io/github/repo-size/functy23/MiniWorldPkgUnpacker?style=flat&logo=github)](https://github.com/functy23/MiniWorldPkgUnpacker)
[![Contributors](https://img.shields.io/github/contributors/functy23/MiniWorldPkgUnpacker?color=ee8449&logo=githubsponsors)](https://github.com/functy23/MiniWorldPkgUnpacker/graphs/contributors)

[Issues](https://github.com/functy23/MiniWorldPkgUnpacker/issues) • [格式文档](../AGENTS.md)

[English](../README.md) | **简体中文**
</div>

---

## 概述

迷你世界把游戏资源打包在自研 **"Rainbow" 引擎**的 `.pkg` 容器里。本项目逆向
了该容器格式与全部纹理编码，可把整棵资源树还原成普通文件，并把
**21,000+ 张纹理解码为标准 PNG**。

支持三个版本分支，**按头部版本号自动识别**：

| 分支 | 索引版本 | 结构 | 纹理还原 |
|---|---|---|---|
| 国内版 1.58.2 | `0x00025100` | LZ4 分块数据区 + 路径排序配对 | 21,303 张 PNG |
| **国际版 1.7.x（CREATA）** | `0x000130BA` | 原始数据区 + 路径自带记录索引 | 13,871 张 PNG |
| **国内版 1.61.x（APK）** | `0x00029CC2` | LZ4 分块数据区 + 路径自带 A/B 记录索引 | 26,887 张 PNG + 13 个立方体贴图（1.61.0 样本） |

**支持 Windows / Linux / macOS**（Python 3.8+）。**无需 C++ 编译器**——
Windows 与 Linux 直接用仓库 [`tools/`](../tools) 里自带的预编译 Crunch 解码器。

> 仅供格式研究与学习。解包产物的版权归迷你世界（深圳市迷你玩科技有限公司）
> 所有，请勿传播游戏资源本身。

## 仓库结构

- [`UnpackAll.py`](../UnpackAll.py) — **一键脚本**：自动识别版本，解包 + 全部纹理
  转 PNG，输出到 `unpack/`；也可直接传入 APK，按加载优先级合并全部内嵌 pkg
- [`apk_support.py`](../apk_support.py) — APK 包发现、`game_setting.json` 优先级
  排序与安全提取
- [`unpack_pkg_intl.py`](../unpack_pkg_intl.py) + [`pkg_intl.py`](../pkg_intl.py) —
  **国际版**（1.7.x）解包器与索引解析库
- [`unpack_common_res.py`](../unpack_common_res.py) — **国内版** 1.58.2 / 1.61.x
  解包器：解析容器、LZ4 分块流、文件索引与路径表
- [`convert_textures.py`](../convert_textures.py) — ASTC / RGB 系纹理 → PNG
- [`convert_fmt65.py`](../convert_fmt65.py) + [`tools/crn2rgba.cpp`](../tools/crn2rgba.cpp) —
  Crunch (CRN) / ETC2A 纹理 → PNG，使用 `tools/` 内自带解码器
  （`crn2rgba_linux_x64` / `crn2rgba_linux_arm64` / `crn2rgba_x64.exe` / `crn2rgba_arm64.exe`）
- [`tests/smoke_test.py`](../tests/smoke_test.py) — 自包含 CI 测试（合成 pkg，无需游戏资源）
- [`tests/test_pairing.py`](../tests/test_pairing.py) — 配对回归测试：路径 ↔ 记录
  配对、`Y == 0` 占位去重、新版路径表 `[L][path][A]` 布局
- [`tests/test_linux_binary.py`](../tests/test_linux_binary.py) — 守住仓库自带的
  Linux 解码器：解一个合成 ETC2A 夹具，并与现场编译版逐字节比对
- [`AGENTS.md`](../AGENTS.md) — 完整格式文档（含全部结构体与偏移）

## 用法

### 快速开始（推荐）

把仓库 clone 到任意目录，在仓库根目录执行：

```bash
# 1. 安装 Python 依赖
pip install lz4 pillow astc_encoder_py
#   macOS Homebrew 或部分 Linux 发行版需加 --break-system-packages：
# pip3 install --break-system-packages lz4 pillow astc_encoder_py

# 2. 无需再装任何东西——Crunch 解码器已自动处理：
#    Windows / Linux：直接用 tools/ 里的预编译二进制
#    macOS：现场编译（xcode-select --install 提供编译器）

python UnpackAll.py "路径/到/common_res.pkg"        # Windows
python3 UnpackAll.py "路径/到/common_res.pkg"       # Linux / macOS

# 也可以直接传完整 APK：自动提取并合并全部 assets/*.pkg；
# 有 64 位 game_script.pkg 时会跳过重复的 game_script32.pkg
python3 UnpackAll.py "路径/到/迷你世界.apk"
```

一条命令完成：**按头部版本号自动选择解包器** → 解包 → 全部纹理转 PNG
（自动编译解码器、自动修复纹理方向）。产物输出到 **当前目录的 `unpack/`**：

```
unpack/
├── resources/minigame/...   全部资源；*.png 已原地转为可预览的标准 PNG
├── script/...               启动配置 JSON 与 Lua 脚本（明文）
├── systemdefault/...
├── _containers/...          国内版专有：服务器下发资源的占位 blob（按 X 去重）+ manifest
└── _unpack_report.json      解包统计（md5 校验、解码分支、扩展名一致性）
```

> 注意：`*.png` 会被原地替换为转换后的标准 PNG（原始引擎纹理数据被覆盖）；
> `.ogg` / `.json` / `.lua` 等非纹理文件原样保留。

### 分步执行（与 UnpackAll.py 等价）

脚本与 `tools/` 的相对位置需保持仓库结构，**所有命令在仓库根目录执行**：

```bash
pip install lz4 pillow astc_encoder_py

# 1. 解包容器
#    国内版 1.58.2（约 3-5 分钟，产物约 2.6 GB）
python3 unpack_common_res.py "迷你世界_1.58.2/assets/common_res.pkg" common_res_unpacked

#    国内版 1.61.x（ver 0x29CC2，同一个解包器自动识别）
python3 unpack_common_res.py "miniworld/assets/common_res.pkg" common_res_unpacked

#    国际版 1.7.x（667 MB 包约 5 秒，产物约 870 MB）
python3 unpack_pkg_intl.py "Mini+World_+CREATA_1.7.15_APKPure/assets/common_res.pkg" unpack

# 2. 准备 Crunch 解码器（一次性）。UnpackAll.py 会自动完成；手动做的话：
#    Linux —— 不用编译，仓库自带静态链接二进制：
cp tools/crn2rgba_linux_x64 tools/crn2rgba          # x86_64
cp tools/crn2rgba_linux_arm64 tools/crn2rgba        # aarch64 / ARM 服务器
#    macOS —— 现场编译（Apple clang 默认 C++98，必须带 -std=c++11）：
c++ -O2 -std=c++11 -fno-strict-aliasing -w -I tools tools/crn2rgba.cpp -o tools/crn2rgba
#    Windows —— 复制自带 exe，或用 MSVC / MinGW 编译：
copy tools\crn2rgba_x64.exe tools\crn2rgba.exe      # x64
copy tools\crn2rgba_arm64.exe tools\crn2rgba.exe    # ARM64
cl /O2 /EHsc /W0 /nologo /Itools tools\crn2rgba.cpp /Fe:tools\crn2rgba.exe

# 3. 转换纹理为 PNG（输出到 decoded_png/，保持原目录结构）
#    python3 convert_textures.py [解包目录] [PNG输出目录]  —— ASTC 4x4/6x6、RGB24、RGBA32、R8 等
python3 convert_textures.py common_res_unpacked decoded_png

#    python3 convert_fmt65.py [解包目录] [PNG输出目录] [crn2rgba 路径] —— Crunch/ETC2A
python3 convert_fmt65.py common_res_unpacked decoded_png tools/crn2rgba
```

### 跑测试

```bash
python3 tests/smoke_test.py        # 合成 pkg 完整往返
python3 tests/test_pairing.py      # 路径 ↔ 记录配对回归
python3 tests/test_linux_binary.py # 预编译解码器 vs 现场编译
```

三个测试的输入都是现场合成的（临时 `.pkg`、合成 ETC2A `.crn` 夹具），
不依赖任何游戏资源，CI 上可直接跑。

## 常见问题

- **图片上下颠倒**：GPU 纹理按 OpenGL 惯例自下而上存储，两个转换脚本
  默认垂直翻转（`FLIP_VERTICAL = True`）；若方向不对，改成 `False`
  后删掉输出目录里的 PNG 重跑对应脚本。
- **重复转换**：转换脚本默认跳过已存在的 PNG；fmt65 脚本可加 `--force`
  强制重转，其余删除输出目录里的旧 PNG 即可。
- **Linux 编译报 `fatal error: 'malloc/malloc.h' file not found`**：你的检出
  早于修复，`git pull` 即可（头文件只在 `__APPLE__` 下包含 `<malloc/malloc.h>`，
  其他平台用 `<malloc.h>`）。也可以完全不编译：
  `cp tools/crn2rgba_linux_x64 tools/crn2rgba`。
- **支持的 pkg（国内版 1.58.2）**：`common_res.pkg`（107,211 条路径 / 49,031
  个文件）、`core_res.pkg`（6,810 条）、`game_script.pkg`（10,666 条），
  三者 MD5 全部通过。`first_res.pkg`、`material_ogles2.pkg`、
  `material_ogles3.pkg` 头部版本号相同，但**路径表是另一种变体**（路径数
  != `N + M`，`../script/` 排序规则不适用），解包器现在会**直接报错拒绝**，
  不再静默产出错位目录树。这三个包尚未破解，属待办。
- **支持的 pkg（国际版 1.7.x）**：`common_res.pkg` / `game_res.pkg` /
  `script_res.pkg` / `material_ogles2.pkg` / `material_ogles3.pkg` /
  `first_res.pkg` / `game_language.pkg`（**全部 8 个包均实测解析通过**）。
  `remote_res.pkg` 结构可解，但其记录 `X` 恒为 16、内容不在包内（服务器按需
  下发），提取出来的是同一段占位数据。
- **支持的 pkg（国内版 1.61.x / `0x00029CC2`）**：新路径表为
  `[L][path][pad][A]`，A 是直接记录索引（bit31 选 B 记录）。1.61.0 样本 APK
  的 6 个有效包全部解析通过：`first_res`、`material_ogles2`、`game_script`、
  `material_ogles3`、`core_res`、`common_res`；APK 模式会跳过重复的 32 位
  `game_script32.pkg`。
- **三个版本不能混用脚本**：国内版 1.58.2 与 1.61.x 共用
  `unpack_common_res.py`（按版本选择索引解析器），国际版走
  `unpack_pkg_intl.py`；`UnpackAll.py` 会自动判断版本号分派。

## 格式逆向摘要

### 国际版（1.7.x，ver `0x000130BA`）

```
[16B 头]  u32 ver=0x000130BA | u32 17 | u32 index_offset | u32 index_size
[数据区]  原始字节（无 LZ4 分块）；记录 X 即文件偏移，Y 即长度
[索引区]  单个 LZ4 块（u32 解压后大小 + 块），解压后：
    u32 N
    N 条变长记录（长度靠 X 链判定）：
        44B = [16B 内容md5][u32 X][u32 Y][u32 Z][16B H2]   # Z 的 bit5 置位
        28B = [16B 内容md5][u32 X][u32 Y][u32 Z]           # Z 的 bit5 清零
    （变体 B 专有）16B 页脚
    u32 C
    C 条路径条目，紧凑无填充：[u32 L][L 字节路径][u32 A]
```

- **路径 ↔ 记录配对（核心）**：路径 `k` 的记录索引 = **紧跟在它后面**的那个 u32
  —— 布局是 `[u32 L][path][u32 A]`。已验证 100%：ogg 2,719/2,719 · vmo 108/108 ·
  zip 14/14 · dls 1/1 · json 144/144 · png 13,879/13,879。
  ⚠️ 若误读成 `[A][L][path]`，索引会错位到前一条，表现为「92% 命中」的假象。
- **载荷解码看 Z 的 bit0，不是 bit5**：`Z ∈ {1, 33}` 为 `[u32 usize][LZ4 块]`；
  `Z ∈ {0, 32}` 为原始字节。（Z 的 bit5 是记录种类标志：置位即 44 字节记录。）

### 国内版（1.58.2，ver `0x00025100`）

```
[16B 头]  u32 ver=0x00025100 | u32 17 | u32 index_offset | u32 index_size
[数据区]  连续 LZ4 块（每块 256 KB），块表在索引尾部
[索引区]  LZ4 压缩，解压后：
    44B 文件记录 × N  (内容 MD5 | 流偏移 X | 大小 Y | H2 | Z)
    12B 引导记录 × M
    路径表，随后是分块表
```

- `X` 为文件坐标（流内偏移 = X − 16）；记录链严格衔接，总长与解压流精确一致。
- **路径 ↔ 记录配对**：把全部路径按字节序排序，前 `M` 条（全是 `../script/...`）
  对应引导记录，其余按流序对应文件记录。已在真实 1.58.2 包上逐条复核：把解出的
  49,031 个文件按扩展名嗅探魔数，**47,374 / 47,374 通过、0 反例**。
  ⚠️ 路径表里每条路径后面那个 u32 **不是记录索引**（只有 1,346 条置了 bit31，
  按它取记录只有 ~30% 命中）。
- **服务器下发资源（`Y == 0`，58,180 条路径）**：内容**不在包内**——`X` 指向另一个
  真实记录，绝大多数是同目录的 `all.filelist`（3,797 组里有 3,796 组如此，剩下
  一组指向共享的 `100000.uprefab`）。其中 57,528 条位于
  `resources/minigame/remotes/entity/**`（玩家装扮、武器外观等按需下载资源）。
  这类记录的 **`Z` 不是大小而是资源组 id**：`Z >> 2` 恒等于目标记录的
  `Z >> 2`（58,180/58,180 全部成立）。因此这些路径**不会写到原路径**，而是按
  `X` 去重后落到 `_containers/`，完整映射（`groups` + `placeholders`，含
  `group_id` 与服务器端 `H1` md5）写在 `_containers/manifest.json`。

### 国内版 1.61.x（ver `0x00029CC2`）

1.61.0 Android APK 使用的新分支；A/B 记录结构与 1.58.2 相同，但路径表和
分块表变了：

```
[16B 头]  u32 ver=0x00029CC2 | u32 17 | u32 index_offset | u32 index_size
[数据区]  LZ4 分块流；记录 X 是流坐标（流内偏移 = X - 16）
[索引区]  单个 LZ4 块，解压后：
    u32 N; N × [16B md5][u32 X][u32 Y][16B H2][u32 Z]     # 44B A 记录
    u32 M; M × [u32 X][u32 Y][u32 Z]                       # 12B B 记录
    u32 C; C × [u32 L][path][pad4][u32 A]                  # A 在路径之后
    u32 chunk_count; chunk_count × [u32 usize][u32 zsize]
```

- 路径后的 `A` 是**直接记录索引**：bit31 清零选 A 记录，置位选 B 记录。
- A 记录带内容 MD5；B 记录没有 MD5。`Y == 0` 的 A 记录仍是服务器下发占位，
  按 X 去重写入 `_containers/`。
- `UnpackAll.py` 接收 APK 时读取 `assets/game_setting.json`，按优先级处理
  全部内嵌包，并在存在 `game_script.pkg` 时跳过 `game_script32.pkg`。

### 纹理

格式枚举与 **Unity TextureFormat** 一致（1=Alpha8, 3=RGB24, 4=RGBA32,
48=ASTC4x4, 50=ASTC6x6, 63=R8, 65=Crunch…）。容器头含宽/高/mip 级数，
数据区为 mip0 在前的 mip 链。

| | 国内版 1.58.2 | 国际版 1.7.x |
|---|---|---|
| 魔数 | `0x59A21C2C`（偏移 4） | `0x054C8245`（偏移 8） |
| 数据起始 | 107 | 107 |

`fmt 65`（数量最多）为 **Crunch (.CRN) 容器封装的 ETC2A**：签名 `0x4878`，
头字段大端，与 Unity-Technologies/crunch 的 `unity` 分支兼容（上游 master
不支持 format 12 = ETC2A）。解码用
[`tools/crn2rgba.cpp`](../tools/crn2rgba.cpp)（crn_decomp + iOrange/etcdec.h 的
ETC2A→RGBA）。仓库直接附带可执行文件：`crn2rgba_linux_x64` /
`crn2rgba_linux_arm64`（静态 musl，任意发行版、无 glibc 版本问题）、
`crn2rgba_x64.exe` / `crn2rgba_arm64.exe`，因此只有 macOS 需要本机编译器：
`c++ -O2 -std=c++11 -fno-strict-aliasing -w -I tools tools/crn2rgba.cpp -o tools/crn2rgba`。

## 成果

| 类别 | 数量 | 结果 |
|---|---|---|
| 纹理 → PNG | 21,303（国内版） | 全部成功（13 个立方体天空图仅提取未拼装） |
| 纹理 → PNG | 13,871（国际版） | 全部成功（8 个立方体天空图仅提取未拼装） |
| 纹理 → PNG | 26,887 张标准 PNG + 13 个立方体容器（国内版 1.61.0 APK） | 全部解码；立方体贴图仅提取未拼装 |
| 音频 `.ogg` | 3,227（国内版）/ 2,719（国际版） | 原生可读 |
| 配置 `.json` / `.xml` / `.csv` | 1,500+ / 565 | 原生可读 |
| 启动 Lua 脚本 | 1,346（国内版） | 明文 |
| 完整性 | — | 每条记录 MD5 全部通过（100%），0 错误 |
| 内容嗅探 | 47,374（国内版） | 扩展名 ↔ 魔数，0 反例 |
| 服务器下发资源 | 58,180 条路径 → 3,797 个 blob（国内版） | 内容不在包内，见 `_containers/` |

1.61.0 样本 APK（6 个有效包，跳过 `game_script32`）共解出 162,086 个资源文件、
26,887 张标准 PNG 和 13 个立方体容器；A 记录 MD5 全部通过，common_res 的 61,356 条占位路径按 3,903
个资源组全部校验通过。

国际版 `common_res.pkg`（667 MB）解包耗时 **4.6 秒**（~132 MB/s）：
写出 33,283 个文件，MD5 **33,283/33,283** 通过。

## 许可证

以 [MIT 许可证](../LICENSE) 发布。

用本工具解包出的游戏资源版权归其所有者；本仓库仅包含逆向所得的
工具链与文档。
