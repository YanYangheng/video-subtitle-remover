# Video Subtitle Remover · macOS 源码版

此 Fork 基于 [YaoFANGUK/video-subtitle-remover](https://github.com/YaoFANGUK/video-subtitle-remover) 的 `66241f6`。在 Apple Silicon 上使用独立的 Python 3.12 环境运行，并提供可从访达双击启动图形界面的 macOS App。

## 此 Fork 的改动

- macOS 优先使用 PATH 中的 FFmpeg，例如 Homebrew 安装的 ARM64 版本。找不到时回退到上游随仓库附带的二进制。调用外部 FFmpeg 时保留它的文件权限。
- `scripts/macos/` 提供本地 App 构建脚本。它编译原生启动器，使用创建时选定的虚拟环境运行上游 `gui.py`，并将启动日志和缓存放在源码目录内。
- 本地环境、日志、缓存和处理结果由 Git 忽略。原有修补算法和上游许可证沿用上游版本。

## 安装与启动

适用于 Apple Silicon。需要 Git、Homebrew 和 Xcode Command Line Tools。以下命令在终端执行。

```bash
xcode-select --install
brew install python@3.12 ffmpeg
git clone https://github.com/YanYangheng/video-subtitle-remover.git
cd video-subtitle-remover
/opt/homebrew/opt/python@3.12/bin/python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt \
  torch==2.7.0 torchvision==0.22.0 paddlepaddle==3.0.0
.venv/bin/python -m pip check
```

终端启动图形界面：

```bash
PYTORCH_ENABLE_MPS_FALLBACK=1 .venv/bin/python -X faulthandler -u gui.py
```

从访达启动：

```bash
.venv/bin/python scripts/macos/install-launcher.py
```

双击 `~/Applications/Video Subtitle Remover Source.app`。启动器使用安装时的源码路径和 Python 路径。移动仓库或重建虚拟环境后，移除旧启动器并重新运行安装命令。

## 使用

在图形界面选择 **Open** 导入视频，在画面预览里框出要修补的文字区域，选择处理模型并点击 **Run**。固定在画面中央的文字可以先用 **STTN Smart Erase** 测短样片。

命令行示例，区域坐标依次为 `YMIN YMAX XMIN XMAX`。可重复使用 `-c` 指定多个框：

```bash
PYTORCH_ENABLE_MPS_FALLBACK=1 .venv/bin/python backend/main.py \
  -i input.mp4 -o repaired.mp4 --inpaint-mode sttn-auto \
  -c 425 474 367 910 -c 491 538 453 826
```

示例坐标针对 1280×720 画面的特定文字位置，按实际视频调整。

## 验证与排错

- 本机 ARM64 源码环境已用 STTN Smart Erase 和 MPS 处理过 1280×720、30 fps 视频，并核对了输出帧数。模型对复杂背景的修补仍可能留下文字淡痕。
- 双击 App 后如果窗口没有出现，检查 `logs/gui-launch.log`，或用上面的终端命令查看报错。
- 用 `which ffmpeg` 和 `ffmpeg -version` 检查 FFmpeg。可运行 `.venv/bin/python -c 'import torch; print(torch.backends.mps.is_available())'` 检查 MPS。当前版本的 ProPainter 在没有 CUDA 时使用 CPU。
- 源码许可见 [LICENSE](LICENSE)。各模型和权重需遵守其许可条款。
