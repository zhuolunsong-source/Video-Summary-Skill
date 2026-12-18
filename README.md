# 视频研读skill

将学术视频整理为详细图文Word报告，结合本地时间戳转写、原始幻灯截图、讲者观点及权威资料对照，严格使用155条[中英文术语表](references/terminology.tsv)。

## 公司电脑：文件夹内配置

本技能不调用系统安装器，不修改Windows、System32、Program Files、注册表、系统PATH、执行策略、驱动或全局Python。所有依赖、模型、缓存和临时文件均放在选定的工作文件夹。默认也不写入Codex全局技能目录。

优先使用公司已批准的Python 3.10+：
```powershell
python install.py --destination 'D:\Work\video-reading' --device cpu --model tiny
```
正式研读默认large-v3；设备auto会尝试已有NVIDIA显卡。首次快速验收可选tiny模型，完成后切换large-v3。

如果公司允许执行PowerShell脚本，也可用：
```powershell
.\install.ps1 -PythonPath 'D:\ApprovedPython\python.exe' -Destination 'D:\Work\video-reading' -Device auto
```
若没有现成Python但公司允许便携程序，PowerShell入口提供显式`-PortablePython`参数，将官方Python x64 ZIP解压到工作文件夹内，无系统级安装。若脚本被执行策略阻止，停止并联系IT，不加Bypass、不修改策略。

IT或有获批Python的准备机也可生成目录内便携环境：
```powershell
python install.py --portable-python --destination 'D:\Work\video-reading' --device cpu --model tiny
```
这会下载应用专用Python ZIP及依赖、模型至目标目录。可按公司流程由IT分发，不能保证公司应用管控允许运行便携程序。

macOS/Linux仅使用已有获批Python，运行install.py；不调用sudo、brew、apt或其他系统安装方式。缺少主机运行条件时由IT提供。

完整步骤、目录布局、GPU与离线说明见[公司电脑配置与运行](references/setup.md)。下载本仓库的完整ZIP并解压，不能只保存SKILL.md。

## 使用与输出

按公司许可的方式将完整目录添加为Codex技能，调用：
> 使用 $video-reading 研读我指定的视频，沿用提供的报告样式，生成详细图文Word报告。

完整要求见[SKILL.md](SKILL.md)。顺序是：确定范围、语音转写、结合幻灯核实、核心截图、详细研读、权威资料对照、术语统一、Word校对交付。

每个视频：**编号＋中文主标题 → 英文原讲题 → 讲者与时长 → 分主题正文及截图 → 问答与回看时间点**。
最终报告包含视频索引、详细图文研读、资料对照、参考来源、原始视频回看索引。每份报告编号从A重置，保留用户对旧报告的修改。

截图对照相邻时间点，确认动画展开。讲者幻灯、讲者自述、权威资料口径分别呈现，不强行合并。preventive/prophylactic treatment统一译为“预防性治疗”；工作记录、制作说明与作者附加边界说明只在对话展示。

## 随包文件

- 语音识别、截图、术语检查、文件夹内环境配置脚本。
- 完整155条中英文术语及严格约束说明。
- Windows与Python配置入口，默认官方PyPI，支持公司镜像。
- [安装与功能验收](references/validation.md)：已测试内容、平台限制及复验命令。

语音与截图在本地运行，不需要第三方转写服务密钥。首次下载依赖与模型需要网络；模型权重通过配置脚本下载，没有直接放进Git。Word分页渲染使用公司已有工具，不安装办公套件。

本技能独立仓库：https://github.com/zhuolunsong-source/Video-Summary-Skill 。

在仓库页面选择Code → Download ZIP，解压后从包含SKILL.md的根目录执行上述配置命令。所有代码、术语表和说明均在该仓库内；不需要另外下载旧仓库内容。
