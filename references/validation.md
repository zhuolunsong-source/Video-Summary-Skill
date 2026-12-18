# 安装与功能验收

## 公司电脑模式的实际测试

测试主机为Windows，已清空PYTHONPATH。在新的工作文件夹内，从python.org下载Python 3.12.10 x64嵌入式ZIP，解压并配置应用专用依赖；没有运行Python系统安装器。通过Python入口实际执行 `install.py --portable-python --device cpu --model tiny`。

| 验收项目 | 结果 |
| --- | --- |
| Python ZIP及pip wheel下载、pip wheel SHA256核对 | 通过 |
| 独立便携Python、依赖及缓存均位于指定工作文件夹 | 通过 |
| 全新模型下载tiny，无第三方ASR密钥 | 通过 |
| 便携环境pip check | 通过 |
| 读取约8秒含真实语音的MP4，实际CPU转写 | 通过 |
| JSON/TXT/SRT及起止时间戳 | 通过 |
| 随包FFmpeg提取3个指定时间点 | 通过 |
| 术语检测，包括Word中两个run拆开的禁用词 | 通过，正确返回非零退出码 |

PowerShell入口在当前主机因执行策略被拦截。未修改策略、未加入Bypass；改用已有Python准备便携包。未宣称该PowerShell入口在受限策略下可运行。

## 此前独立虚拟环境的测试

在两个新建的Python 3.10虚拟环境中，从零配置依赖，不借用原有ASR模块：install.py和早期PowerShell入口均曾完成配置；更新后的bootstrap的auto模式自动安装本地NVIDIA运行库，实际推理选择CUDA成功。tiny和large-v3在RTX3060笔记本GPU（6GB显存）均实际推理通过；large-v3本项复用已有模型权重。
Word生成、嵌入截图、155条术语复制、正常报告通过及禁用译法拦截均验证通过。早期PowerShell入口的成功不能代替公司策略下的最新入口验证。

## 配置修正

- 移除winget及任何系统Python安装分支。
- 默认输出到工作目录，停止默认写Codex全局技能目录。
- 加入受保护目录检查，缓存与临时文件收拢至state。
- 不修改注册表、系统PATH、执行策略、显卡驱动或全局Python。
- 原机器pip镜像连接超时，默认改为显式官方PyPI；企业镜像通过参数指定，不改全局pip配置。

## 测试范围

这是新建运行目录/新依赖环境的功能验收，不是全新操作系统虚拟机测试。主机已有Windows运行条件及NVIDIA驱动。便携Python 3.12环境本次验证CPU；GPU实测在新建Python 3.10虚拟环境完成。尚未在macOS/Linux实机验证，也不能保证公司应用管控允许便携Python或FFmpeg运行。
语音片段约8秒，仅验证端到端功能，不据此声称长视频转写准确率。首次下载模型验收使用tiny；large-v3推理使用已有权重。
测试片段、视频、内部Word与模型权重不上传GitHub。

## 公司IT复验

1. 在获批路径配置完整技能；执行策略禁止PowerShell时保持禁止，使用已有获批Python或由IT准备便携目录。
2. 使用runtime.json所指Python执行pip check。
3. 对自己的一段含语音MP4执行transcribe.py，检查device、segments、时间戳及三种输出。
4. 用frames.py抽取时长内3个点，核对尺寸及实际内容。
5. 用check_terms.py确认正常文本通过、禁用译法被拦截。
6. 正式研读切换large-v3并结合画面复核人名、药名和数字；Word使用公司已有工具逐页检查。
