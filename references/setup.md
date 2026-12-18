# 公司电脑的便携配置与运行

## 原则

所有技能代码、依赖、模型、缓存和临时文件都放在用户选择的获批工作文件夹。没有管理员安装，不调用winget或MSI/EXE安装器，不写Windows/System32/Program Files，不改注册表、系统PATH、执行策略或全局Python，不安装/更新驱动。
代码下载/解压到工作文件夹与系统级安装不同，但仍须符合公司策略。若应用管控禁止便携Python、FFmpeg或下载模型，停止并请IT提供获批的运行环境/离线包，不绕过管控。

## Windows：使用已有获批Python

下载Video-Summary-Skill整个仓库并解压，不要只下载SKILL.md；下文命令在含SKILL.md的根目录执行。在PowerShell中指定获准写入的目标文件夹：
```powershell
.\install.ps1 -PythonPath 'D:\ApprovedPython\python.exe' -Destination 'D:\Work\video-reading' -Device auto
```
此入口仅用现有Python创建目标目录内的.venv并下载依赖与模型，不更改该Python。可用 `-Model tiny -Device cpu` 快速验收，正式研读默认large-v3。脚本因公司执行策略被阻止时停止，由IT选择获准的运行方式；不要修改执行策略。

## Windows：公司允许便携Python，但没有现成Python

可选的显式参数，不会因缺少Python而自动安装系统软件：
```powershell
.\install.ps1 -PortablePython -Destination 'D:\Work\video-reading' -Device cpu -Model tiny
```
此分支从python.org下载Python 3.12.10 x64嵌入式ZIP并解压至`runtime/python`。从PyPI下载pip wheel并核对其SHA256，在相同目录内配置依赖，不运行Python系统安装器。不注册文件关联或系统服务。
本包将嵌入式Python作为应用专用运行时管理，不能把它当作通用系统Python或用来维护其他项目。正式部署可优先使用IT指定版本的Python和审核后的依赖包。

## macOS/Linux

仅使用已有获批Python 3.10+，不调用brew/apt/sudo等系统安装：
```sh
python3 install.py --destination /approved/work/video-reading --device cpu
```
主机缺少Python或venv支持时请IT提供；不自动修改系统。macOS当前使用CPU，不使用Metal。Linux GPU依赖已有兼容NVIDIA驱动。

## 文件布局与首次使用

- `SKILL.md`、`scripts/`、`references/`、`agents/`：完整技能及严格术语表。
- `.venv/`：已有Python模式的本地依赖环境。
- `runtime/python/`：可选便携Python及其应用专用依赖。
- `models/`：本地语音识别模型。
- `state/`：pip/Hugging Face缓存、下载、临时文件、Python缓存。
- `runtime.json`：本机Python路径、模型及设备配置，不上传Git。

默认目标是源码目录旁的video-reading-configured，也可明确指定。已存在的目标目录不会被自动覆盖。配置完成后按公司许可方式将该完整目录添加为Codex技能；不自动写Codex全局目录。
通过Codex技能安装器仅复制文件时，首次调用必须检查环境：已有获批Python运行bootstrap；便携模式使用目录内的python运行bootstrap并加--portable。单纯下载源码不等于环境已经配置。
依赖与模型首次下载需联网，模型约数GB。默认用官方PyPI；企业镜像可用安装入口的-IndexUrl或Python入口的--index-url指定，不改全局pip配置。网络失败明确报错，不能宣称配置完成。

## 运行命令

优先读取runtime.json的python字段，用该本地Python执行。例如已有Python模式：
```powershell
.\.venv\Scripts\python.exe scripts\transcribe.py 'D:\Videos\talk.mp4' --out 'D:\Work\batch1\A1' --language en
.\.venv\Scripts\python.exe scripts\frames.py 'D:\Videos\talk.mp4' --at 450 --out 'D:\Work\batch1\A1\frames'
.\.venv\Scripts\python.exe scripts\check_terms.py 'D:\Work\report.docx'
```
便携模式将Python路径换成`runtime/python/python.exe`。macOS/Linux换成`.venv/bin/python`。语言不明确时省略--language检测。转写产生JSON、TXT、SRT和partial文件，完成前不要将partial当最终稿。
默认截图目标点及+12、+25秒，必须逐张查看，勿跨入下一张幻灯；可用--offsets覆盖。FFmpeg随Python依赖下载到工作文件夹，不要求把FFmpeg复制到System32。
GPU auto使用int8_float16单视频推理，依赖已有驱动，尝试从PyPI配置本地CUDA运行库。运行失败回退CPU；强制cuda模式明确报错。不运行任何驱动安装程序。

## 离线与公司分发

IT可在相同操作系统与Python版本的联网准备机生成完整便携目录/依赖wheel包及模型，再按公司流程分发。目标机从获批本地目录运行；runtime.json中的绝对路径搬迁后需重新核对。没有提供跨系统通用离线二进制包，也不能保证公司会允许可执行文件运行。
Word生成依赖随包配置；最终分页渲染使用公司已有Word/宿主文档工具，无渲染能力在对话说明，不安装办公套件。

## 上游来源

- Python应用本地ZIP：https://docs.python.org/3.12/using/windows.html#the-embeddable-package
- faster-whisper（MIT）：https://github.com/SYSTRAN/faster-whisper
- CTranslate2（MIT）：https://github.com/OpenNMT/CTranslate2
- 模型：https://huggingface.co/Systran/faster-whisper-large-v3
- PyAV：https://github.com/PyAV-Org/PyAV
- imageio-ffmpeg：https://github.com/imageio/imageio-ffmpeg
- NVIDIA库由pip按发行许可下载，不含驱动。

PowerShell入口若被执行策略拦截：不要使用-ExecutionPolicy Bypass或Set-ExecutionPolicy。已有获批Python时可用Python入口。IT准备机可运行 `python install.py --portable-python --destination <目录>` 生成便携环境，目标机是否允许执行由公司决定。
