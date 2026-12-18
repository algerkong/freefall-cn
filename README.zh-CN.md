[English](README.md) | **简体中文**

<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/freefall-logo-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/freefall-logo-light.png">
    <img src="assets/freefall-logo-light.png" alt="Freefall" width="320">
  </picture>
</h1>

<p align="center">
  <a href="https://github.com/walidboulanouar/freefall/actions/workflows/ci.yml"><img src="https://github.com/walidboulanouar/freefall/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="许可证：MIT"></a>
  <img src="https://img.shields.io/badge/macOS-14%2B-black?logo=apple" alt="macOS 14 或更高版本">
  <img src="https://img.shields.io/badge/Windows-preview-0078D4" alt="Windows 预览版">
  <img src="https://img.shields.io/badge/Linux-preview-555555" alt="Linux 预览版">
</p>

<p align="center"><b>OpenAI Skydive 的头号开源替代品。说句话，它就点。</b></p>

<p align="center">
  <img src="assets/freefall-hook-talk-small.gif" alt="运行中的 Freefall：你说出想要什么，Freefall 伙伴就飞到屏幕上正确的位置并完成操作。" width="420">
</p>

Freefall 是一款面向 Mac、Windows 和 Linux（Windows 和 Linux 为预览版）的语音与屏幕代理，可搭配任意模型使用：OpenAI、Anthropic、Google Gemini、OpenRouter，或运行在你本机的模型。它会流式传输你的屏幕和语音，在你还在说话时就开始行动，并把快速判断交给快速的决策模型，让大模型只负责规划。

## 安装

0.3.0 版（2026 年 12 月 17 日）支持 Mac、Windows 和 Linux。Mac：macOS 14 或更高版本，Apple 芯片；不支持 Intel Mac（[见下文](#intel-mac)）。Windows 和 Linux 处于预览阶段：Windows MSI（尚未签名）和 Linux AppImage 位于[发布页面](https://github.com/walidboulanouar/freefall/releases/latest)。

<p>
  <a href="https://github.com/walidboulanouar/freefall/releases/latest/download/Freefall-macOS.dmg"><img src="https://img.shields.io/badge/Download-Freefall%20for%20macOS-black?style=for-the-badge&logo=apple" alt="下载 Freefall for macOS（DMG）"></a>
</p>

<p align="center">
  <sub>特别感谢</sub><br>
  <a href="https://looot.ai/?utm_source=freefall&utm_medium=readme&utm_campaign=sponsor&utm_content=readme-top">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/sponsors/looot-banner-dark.png">
      <source media="(prefers-color-scheme: light)" srcset="assets/sponsors/looot-banner-light.png">
      <img src="assets/sponsors/looot-banner-light.png" width="640" alt="looot：给你的代理一个钱包。4,500+ API 任它消费。注册即送 $2 免费额度。">
    </picture>
  </a><br>
  <a href="https://github.com/loootai/looot">在 GitHub 上给 looot 点星</a>
</p>

终端里一行命令（安装前会校验 SHA-256，无需 sudo）：

```bash
curl -fsSL https://walidboulanouar.github.io/freefall/install.sh | sh
```

Homebrew 尚未发布。请使用一行安装脚本或上面的 DMG。

从源码构建（需要命令行工具 `xcode-select --install`，不需要 Xcode，以及 Python 3.11+ 或 [uv](https://docs.astral.sh/uv/)）：

```bash
git clone https://github.com/walidboulanouar/freefall && cd freefall
make app                      # Python brain in .venv + Freefall.app, one command
open app/build/Freefall.app
```

**首次打开 DMG。** Freefall 尚未使用 Apple Developer ID 签名，因此 macOS 会阻止首次打开：

1. 将 Freefall 拖到“应用程序”并打开一次。macOS 会提示无法检查它。
2. 打开“系统设置”>“隐私与安全性”，点击**仍要打开**（在 macOS 14 上也可以右键点击应用并选择**打开**）。

一次就够。一行安装脚本会跳过这一步：它先根据发布版本的 `SHA256SUMS` 校验下载内容，然后才清除 Freefall.app 的隔离标记。

应用会启动自己的大脑。在你做出任何选择之前，首页的**先看它运行**会把“scroll down”当作演练运行：不需要模型、不需要密钥、不需要权限；不会捕获任何内容，也不会有任何数据离开你的 Mac。随后新手引导会请求三项权限，让你选择模型并粘贴其密钥（保存在你的登录钥匙串中），直白地告诉你它会发送什么、发给谁（见[哪些数据会离开你的电脑](#哪些数据会离开你的电脑)），然后运行一次**演练**：Freefall 在你的真实屏幕上规划步骤并显示它将在哪里操作，但不会点击任何东西。还没有密钥？选择**演示**，这是一个无需密钥、无需网络的脚本化模型。

### 使用 AI 代理安装

你可以让 AI 编程代理来安装 Freefall。代理可以下载并构建它；但只有你能授予 macOS 权限，而且权限必须授予 **Freefall**，而不是代理所在的终端或编辑器。授予终端、iTerm、Ghostty、Cursor 或 VS Code 的权限对 Freefall.app 不起作用。

给代理的步骤：

```bash
curl -fsSL https://walidboulanouar.github.io/freefall/install.sh | sh      # checks the SHA-256, installs Freefall.app, opens it
# or, from source:
git clone https://github.com/walidboulanouar/freefall && cd freefall && make app && open app/build/Freefall.app
```

你在打开的 Freefall 窗口中要做的步骤：

1. 选择模型并粘贴其密钥，或选择 **演示**（无需密钥）或 **本地**（本机上的 Ollama）。
2. 阅读会发送什么内容以及发给谁，然后同意。
3. 在系统设置 > 隐私与安全性 > 屏幕与系统音频录制中打开 **Freefall**，然后打开辅助功能（在 macOS 27.3 及更高版本中，此页面名为“系统与 App 保护覆盖”），再打开麦克风。开启屏幕录制后，选择**退出并重新打开**。
4. 按住说话快捷键（默认 ⌃Space）说话，或点击菜单栏图标后输入文字。

随后，代理检查 Freefall.app 本身缺少什么：

```bash
cat ~/Library/Application\ Support/Freefall/readiness.json   # an empty problems list when ready
make doctor                                                  # source checkout only
```

应用会在打开时以及每次请求时写入 `readiness.json`（包含权限、模型密钥是否已保存、说话快捷键；绝不包含密钥或你的文本）。在 `make doctor` 中，**Freefall.app 自身的权限**一节才是关键；顶部的权限属于终端，只对在终端里运行 `freefall run` 有意义。如果某个请求没有反应，应答卡片会指出缺失的权限以及在哪里开启它。

**Linux x86_64 预览。** 一行安装脚本会把 AppImage 放到 `~/.local/bin/freefall`。不带参数运行它会检查连接后退出。对于下载的 AppImage，先运行 `chmod +x Freefall-linux-x86_64.AppImage`，然后把下文的 `freefall` 替换为 `./Freefall-linux-x86_64.AppImage`。

要使用模拟屏幕尝试离线演示，请打开两个终端。启动前确保没有其他 Freefall 大脑在运行。

1. 在第一个终端运行 `freefall brain --provider fake:demo --decider local`。等待 `brain listening`，并确认它显示 `provider=fake:demo`。
2. 在第二个终端运行 `freefall client --fake --mode dry-run --text hi`。查找 `ok=true` 和一条演练消息。`--fake` 标志模拟桌面。第一条命令选择离线模型。
3. 在第一个终端按 Ctrl+C 停止大脑。

**Python CLI。** 安装 Python CLI 后，运行 `freefall run --provider fake:demo --decider local --text hi`。如果演示中通常的点击位置落在截图之外，它会改用中心位置。

仅终端，不用应用：

```bash
make demo                     # scripted dry run, no key needed
make doctor                   # what is missing, and how to fix it, in plain words
```

要测试服务商访问，运行 `freefall doctor --ping`。这会向每个配置了密钥的支持服务商发送一条短文本请求，可能产生费用。对于匹配的文本服务商会使用你配置的模型，其他则使用默认值。若只测试一个模型，使用 `freefall doctor --ping --ping-spec gemini:YOUR_MODEL_ID`。若 ping 在 20 个 token 内没有返回文本，则无法判断模型访问情况，并会显示为检查失败。

## 工作原理

<p align="center">
  <img src="assets/freefall-feature-how-it-works.png" alt="Freefall 的工作原理：屏幕流和语音输入提供给规划模型，规划模型每行写一条命令；快速决策模型回答快速判断问题；每一行都经过安全闸门，再交给你的 Mac 上的执行器，新帧随后回流。连按两次 Esc 会停止一切；触碰鼠标或键盘会暂停它。">
</p>

```mermaid
flowchart LR
    S[Screen stream<br/>change-gated, timestamped] --> P
    V[Voice<br/>partial transcripts] --> D
    D{Decision model<br/>for me? done? risky?} --> P
    P[Planner model<br/>one command per line] -->|each line as it is written| G
    D --> G
    G[Safety gate<br/>rules, risk, confirmation] --> E[Executor<br/>mouse and keyboard]
    E --> M[Your Mac]
    M -->|fresh frames| S
    U[You: Esc twice,<br/>mouse or keyboard] -.->|stop or pause| E
```

## 功能

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/freefall-readme-hero-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/freefall-readme-hero-light.png">
    <img src="assets/freefall-readme-hero-light.png" alt="说句话，它就点。一条说出的请求“Find Jev in Directory”，Freefall 光标随之移动到 Mac 上通讯录应用的搜索框。">
  </picture>
</p>

- **原生 macOS 应用。** 一款菜单栏应用，支持按住说话（按住说话快捷键，默认 ⌃Space）、显示它即将在哪里操作的屏幕伙伴，以及四种输入模式：演练、后台（在你的指针不动的情况下在另一个应用内工作）、操控和引导（只解释、指示和绘制，从不操作）。见 [macOS 应用](#macos-应用)。
- **语音回复，默认关闭。** 回答以文字形式显示在屏幕上。打开“朗读回复”（设置 > 语音）后，每条回复在到达时都会在你的 Mac 上朗读，无需密钥也无需网络。OpenAI 语音为可选项。说话快捷键（默认 ⌃Space）或 Esc 可立即停止朗读。
- **任意模型。** 一个 `vendor:model` 字符串即可选择规划器：OpenAI、Anthropic、Gemini、OpenRouter、Ollama、LM Studio、vLLM 或任何 OpenAI 兼容服务器。也可以使用你的 ChatGPT 套餐，无需 API 密钥，通过你已登录的 Codex CLI 接入。没有厂商 SDK；每个适配器都是一个轻量 HTTP 客户端。
- **默认就是最佳模型。** 首次启动时，Freefall 会从公开基准测试（[BENCHMARKS.md](BENCHMARKS.md)）中挑选通过所有安全检查的最佳可用模型，并保留该选择。你手动选择的模型始终优先。
- **使用 ChatGPT 登录（Mac）。** 一键运行 Codex 登录并切换到你的 ChatGPT 套餐，之前照常显示披露提示。
- **全双工 Live 语音（可选）。** Google 的 gemini-live-duplex-1 在说话的同时也在听：说话盖过它，它的声音和正在执行的操作就会停止；说“stop”，工作就会停止。见[实时模式](#实时模式预览)。
- **Windows 和 Linux 上首帧前先征得同意。** 客户端会列出所有会收到你屏幕的托管服务，在你同意之前不发送任何内容。
- **连续屏幕。** 使用 ScreenCaptureKit 捕获，只发送发生变化的帧，并经过缩放和添加时间戳。支持 Retina 和多显示器。可通过 `--exclude-app <bundle id>` 将任意应用排除在捕获之外。
- **语音输入。** 实时麦克风或 WAV 文件。你说话时就会检查部分转录，请求一完成代理便开始行动。
- **语音留在你的 Mac 上。** `--stt whisper-local`（设置 > 语音 >“语音留在此 Mac 上”）在本机 127.0.0.1 上的本地 Whisper 服务器上把语音转成文字；其他主机、重定向和代理都会被拒绝。见[语音留在你的 Mac 上](#语音留在你的-mac-上)。
- **说你的语言。** `--stt-language es`（或 fr、de、pt-BR、ar、hi、zh、ja、ko、ru……）会传给语音转文字并告诉规划器如何理解你；命令仍保持英文。
- **即时命令，无需模型。** “scroll down”“next tab”“zoom in”“press cmd+t”“click”“type hello”“open Safari”，以及滚动后的“again”或“a little more”，都会在约一毫秒内运行，不调用模型也不需要密钥，并与其他操作走相同的安全闸门和模式。其他请求交给模型。见[命令语法](#命令语法)。
- **命令随流式输出执行。** 规划器每行写一条命令（`click`、`type`、`press`、`drag`、`scroll`……），每行一完整就立即执行。
- **快速决策模型。** 有边界的问题（这段话是对我说的吗、这一步完成了吗、这个操作有风险吗、计划过时了吗）会交给类型化决策后端：OpenAI Decisions、任意服务商的结构化输出、TypeSafe，或离线启发式。
- **实时与计算机使用模型。** OpenAI Realtime、Gemini Live 和 Gemini Computer Use 都是受支持的服务商。
- **实时模式（预览）。** 一个常开的语音与屏幕会话：一个实时模型在说话的同时听你、看屏幕并通过工具行动。见[实时模式](#实时模式预览)。
- **六个时钟。** 每个操作都会把观察、传输、推理、派发、应用响应和反馈时间记录到本地 JSONL。`freefall replay` 打印表格；`freefall bench` 测量捕获和服务商延迟。
- **MCP 服务器。** `freefall mcp` 让其他代理（Claude Code、Codex、Cursor）通过相同的安全闸门观察屏幕、启动任务并发送命令。见[供其他代理调用 MCP](#供其他代理调用-mcp)。
- **大脑服务器。** `freefall serve` 在本地 WebSocket 后面运行规划器、决策模型、安全闸门和任务列表。macOS 应用向它流式传输帧和音频。
- **不挡你的路。** 应用默认在后台模式下操作，只会在发送、删除、付款或输入密码前询问。连按两次 Esc 会停止一切。除非传入 `--live`，命令行保持演练。见[安全](#安全)。

## 命令行

`make app`（或 `make brain-only` 跳过应用）会把 `freefall` 命令放到 `.venv` 中。也可以手动安装：

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"            # add ,voice for the microphone: ".[dev,voice]"
```

仅使用命令行时，需要为运行它的终端授予屏幕录制、辅助功能和输入监控权限（Mac 应用则需要在 Freefall 本身上授予这些权限），然后检查你的设置。`doctor` 会显示终端的权限以及 Freefall.app 自身的权限、它能看到的 API 密钥（只显示名称，绝不显示值）、选中的模型及其密钥是否可用（在本机和应用中），以及哪些模型有响应，然后用直白的语言列出要修复什么，并给出需要打开的准确系统设置页面：

```bash
freefall doctor
```

在你的真实屏幕上演练。它会打印命令及其将导致的系统事件，不注入任何输入：

```bash
export OPENROUTER_API_KEY=...       # and OPENAI_API_KEY for the decision model
freefall run --dry-run --text "search for Jev in the browser" \
  --provider openrouter:anthropic/claude-haiku-5.5 --decider openai:gpt-6-luna
```

演练看起来没问题后，切换到实时。Freefall 会先要求你确认。在一秒内**连按两次 Esc** 可停止一切；触碰鼠标或键盘会暂停代理。

```bash
freefall run --live --text "search for Jev in the browser" \
  --provider openrouter:anthropic/claude-haiku-5.5 --decider openai:gpt-6-luna
```

用说话代替输入：

```bash
freefall run --voice --provider gemini:gemini-3.1-flash-lite           # microphone
freefall run --voice-file hello.wav --provider gemini:gemini-3.1-flash-lite
freefall run --voice-file hola.wav --stt whisper-local --stt-language es   # voice stays on this Mac (below)
freefall replay runs/                                                  # timing table of the last run
```

### 语音留在你的 Mac 上

`--stt whisper-local`（在应用中：设置 > 语音 >“语音留在此 Mac 上”）在本机的 Whisper 服务器上把语音转成文字。Freefall 只会把音频发送到字面回环地址（127.0.0.1 或 ::1），绝不跟随重定向，忽略此调用中的代理设置，也不发送密钥。开启它时实时模式会被拒绝，因为实时模式会把麦克风流式传输给模型。你请求的文本仍会发送给你选择的模型。不捆绑任何模型；请安装一次服务器（已用 whisper.cpp v1.9.5，提交 `d1be6fde11ac6e0407606b4e42fe72d34add8037` 测试）：

```bash
git clone --depth 1 --branch v1.9.5 https://github.com/ggml-org/whisper.cpp
cmake -S whisper.cpp -B whisper.cpp/build -DCMAKE_BUILD_TYPE=Release -DWHISPER_BUILD_SERVER=ON -DWHISPER_SDL2=OFF -DWHISPER_CURL=OFF
cmake --build whisper.cpp/build -j 8 --target whisper-server
curl -L --fail -o whisper.cpp/models/ggml-base.bin \
  https://huggingface.co/ggerganov/whisper.cpp/resolve/5359861c739e955e79d9a303bcbc70fb988958b1/ggml-base.bin
shasum -a 256 whisper.cpp/models/ggml-base.bin   # 60ed5bc3dd14eea856493d334349b405782ddcaf0028d4b5df4088345fba2efe
whisper.cpp/build/bin/whisper-server --host 127.0.0.1 --port 8178 \
  --inference-path /v1/audio/transcriptions -l auto -m whisper.cpp/models/ggml-base.bin
freefall doctor --stt whisper-local --stt-language es   # does the local server answer?
```

使用多语言模型（不是 `.en`）以支持其他语言，并使用 `-l auto`（服务器自身默认为英语）。换端口：`FREEFALL_WHISPER_LOCAL_BASE_URL=http://127.0.0.1:PORT/v1`。`--stt-language` 接受 ISO 639-1 代码（`es`、`fr`、`de`、`pt-BR`、`ar`、`hi`、`zh`、`ja`、`ko`、`ru`……）。

按应用说明是模型仅在单个应用内遵循的指令。只有当该应用是目标应用或位于前台时，这些说明才会随请求发送，绝不会用于其他应用，也绝不会关闭确认。最多 10 个应用、每个 5 条说明；存储在 `~/.freefall/app-notes.json`。在应用中：设置 > 隐私 > 单个应用的说明，它会列出正在运行的应用，名称与你 Mac 给出的名称一致（因此在法语 Mac 上，Mail 会显示为 Courrier）。在配置中设置 `app_notes = false` 可永不发送它们：

```bash
freefall notes add Mail "Sign emails with 'Best, Sam'"
freefall notes                                                         # list them
freefall notes remove Mail                                             # or: freefall notes clear
```

## 实时模式预览

实时模式保持连接一个实时多模态模型：它持续听你说话，随着屏幕变化观看屏幕（你说话时大约每秒一帧，空闲时更少），并在你还在说话时通过工具调用行动。它与 `--live` 标志彼此独立，后者只用于关闭演练。

- **工具。** `act` 运行命令行，`find` 先从目标应用的无障碍树解析所描述的目标，失败时回退到定位模型，`check` 询问决策模型某件事是否完成，`say` 在对话气泡中显示文本，`task` 把较长的多步骤工作交给常规规划器。
- **相同的安全机制。** 每个操作都经过与 Freefall 其余部分相同的闸门：发送、删除、付款和凭据的确认，演练、后台和操控模式，以及连按两次 Esc。原始坐标只有在 `find` 返回的位置附近才会被接受。
- **隐私。** 实时模式开启时会把你的语音和整个屏幕流式传输给实时模型。在隐私模式下只捕获和读取你选择的应用：无障碍查询只读取该应用，其窗口之外的内容会在帧中被遮蔽。两种模式下都不会读取密码框的值。
- **服务商。** `freefall.toml` 中的 `live_provider`：`gemini-live:<model>`（默认）或 `openai-realtime:<model>`。`qwen:<model>`（Qwen Omni 实时）为实验性且未经测试：CLI 可以使用，应用从不提供。`fake:fixture` 用于离线测试。

在应用的弹出面板中打开 **实时**，或以无头方式运行 `app/build/freefall-client connect --target-app FixtureApp --mode background --live` 开启。无头客户端不发送麦克风音频：实时模式能看到屏幕但听不到你说话，因此只用于测试和基准测试，其可选浮层永远不会显示“正在聆听”。要与实时模式对话，请使用应用。`freefall bench live` 在 `FixtureApp` 上比较实时模式与规划器循环。它会报告运行次数、成功率以及中位和 p95 延迟。对于第一个操作，它还会把时间拆分为从捕获到模型响应、从模型响应到输入发布，以及从发布到结果返回。添加 `--clients headless,overlay` 可用应用所显示的伙伴浮层运行相同请求。每次运行（包括失败）都会写入 `results.json`。

实时模式是预览功能。真实模型的结果仍在测量中，OpenAI Realtime 后端尚未针对实时 API 运行过。

## macOS 应用

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/freefall-app-popover-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/freefall-app-popover-light.png">
    <img src="assets/freefall-app-popover-light.png" alt="Freefall 菜单栏弹出面板：一个让 Freefall 做事的输入框，带有 Control-Space 提示；演练、后台和操控模式切换；以及一个正在运行的任务“Search for Jev”，附有其已完成的步骤、一个等待中的 Press Search 步骤（3 秒）和一个停止按钮。" width="360">
  </picture>
  <img src="assets/freefall-app-onboarding-light.png" alt="Freefall 新手引导，第 4 步（共 6 步）：选择模型，包含服务商菜单、模型名称、用于粘贴密钥到钥匙串的输入框，以及改用 Demo 模型的链接。" width="440">
</p>

Freefall for Mac 是 `app/` 中的菜单栏应用（Swift，macOS 14 或更高版本）。它捕获屏幕，将屏幕与你的语音流式传输给 Freefall 大脑，并执行大脑的命令。使用命令行工具即可构建；不需要 Xcode。

```bash
make app                             # .venv brain + app/build/Freefall.app, ad-hoc signed
make app-debug                       # same with a faster debug build
```

每次临时（ad-hoc）构建都有新签名，而 macOS 会把屏幕录制、辅助功能、输入监控和麦克风权限绑定到签名上，因此重新构建后这些权限会悄悄失效（系统设置仍显示它们对旧构建开启）。如果你经常重新构建，请使用 `make app-stable`：它会在首次运行时在自己的钥匙串中创建一个自签名签名身份（`app/scripts/local-identity.sh`），并用它签名之后的每次构建，这样你授予一次的权限会得以保留。该身份留在你的 Mac 上，并不是 Developer ID。将现有安装从临时签名切换到 `make app-stable` 需要最后再授予一轮权限。

当大脑 URL（默认 `ws://127.0.0.1:8765/v1/session`）没有响应时，应用会用你选择的模型从此文件夹的 `.venv`（或通过 `uv run`）启动大脑，并在你退出时停止它。你在新手引导或设置中粘贴的密钥保存在登录钥匙串中，只作为环境变量交给该大脑进程：绝不通过网络传输，绝不写入文件或日志。保存密钥或选择其他模型会重启该大脑，因此粘贴的密钥会立即生效。如果缺少什么，弹出面板会说明要运行什么。大脑日志位于 `~/Library/Logs/Freefall/brain.log`。

如果你想自己运行大脑（其他端口、远程机器、来自环境的自有密钥），请先启动它，应用会直接使用，或者在设置中关闭“自动启动大脑”。保存在应用中的密钥不会发送给你自己启动的大脑；请在 `freefall serve` 之前将它们导出到环境：

```bash
freefall serve --provider openrouter:anthropic/claude-haiku-5.5 --decider openai:gpt-6-luna
```

**说话：按住 ⌃Space**（Control 和 Space），可在任意应用中，说完后松开。在拥有多个键盘布局的 Mac 上，默认是 ⌃⇧Space（Control+Shift+Space），因为 macOS 在那里用 ⌃Space 切换输入源。也可以在弹出面板中输入。快捷键显示在新手引导的最后一屏、弹出面板询问框下方以及设置 > 快捷键中。在你拥有模型密钥之前，可以尝试新手引导演练中的即时命令，例如“scroll down”。

如果短的按住说话片段被转写成错误语言，请在大脑的 `~/.config/freefall/config.toml` 顶层添加 ISO 639-1 语言代码（例如法语用 `fr`，中文用 `zh`）：

```toml
stt_language = "fr"
```

重启大脑使更改生效（如果应用为你启动大脑，请退出并重新打开应用）。对于你自己启动的大脑，也可以设置 `FREEFALL_STT_LANGUAGE=fr`。该代码会传给语音转文字（OpenAI、Groq、兼容服务器、whisper-local 或 Gemini），并告诉规划器如何理解你；实时模式会自行检测语言。留空或不设置则保持自动语言检测。

设备端 Canary 模型对英语（`en`）、法语（`fr`）、德语（`de`）和西班牙语（`es`）使用此设置。使用 `auto` 或其他语言时，Canary 保持其通常的语言偏好。设备端 Parakeet 和 Whisper 仍会自行检测语言。

**权限。** 新手引导会逐一引导你完成每项权限，并打开正确的系统设置页面。

| 权限 | 用途 |
|---|---|
| 屏幕录制 | 提供给模型的画面帧 |
| 辅助功能 | 按下按钮、聚焦输入框和插入文本；发布输入；感知你何时触碰鼠标或键盘 |
| 麦克风 | 按住说话，仅在按住说话快捷键（默认 ⌃Space）时开启 |
| 输入监控 | 仅当 macOS 在没有它时拒绝只监听输入点时需要 |

如果屏幕捕获无法启动，浮层会说明原因。在系统设置 > 隐私与安全性中检查 Freefall 的屏幕录制权限；授予后，退出并重新打开 Freefall，因为 macOS 只会在新启动时应用该权限。在隐私模式下，选择一个应用并保持其窗口在当前桌面可见，然后重新连接。隐私模式绝不会回退为共享整个显示器。

**四种模式。** 在弹出面板中选择一种。

<p align="center">
  <img src="assets/freefall-feature-modes.png" alt="三种模式。演练会显示它将做什么，但不点击任何东西。后台在目标应用内工作，你的指针从不移动。操控使用真实的鼠标和键盘，你一移动就会接管。连按两次 Esc 会停止一切。">
</p>

| 模式 | 它的作用 | 你的指针 | 当你触碰鼠标或键盘时 |
|---|---|---|---|
| 演练 | 规划输入并在目标处显示伙伴。不发布任何内容。 | 不动 | 当前命令停止 |
| 后台（应用默认） | 通过辅助功能（按下、聚焦、插入文本）在正在处理的应用内操作，否则只向该应用发送输入。另一个应用可以保持在前台。 | 从不移动 | 无影响：可继续在其他应用中工作 |
| 操控 | 像人一样使用真实的鼠标和键盘。需要在设置中允许“允许操控模式”。 | 移动 | 你接管：命令停止，按住的键和按钮被释放 |
| 引导 | 大声回答“我该怎么做……？”，然后把伙伴飞到正确位置并带上标签，还可以画圈、高亮或画箭头。从不点击或输入：应用在此模式下拒绝所有操作命令。 | 从不移动 | 无影响：你本来就是要跟着操作 |

在操控和演练模式下，如果模型仍在规划时移动鼠标或输入，可能会中断请求。当 Freefall 请求批准时，请照常使用确认提示。

在每种模式下，在一秒内**连按两次 Esc** 都会停止一切。需要你确认的操作会显示带“取消”和“现在”的倒计时胶囊：

<p align="center">
  <img src="assets/freefall-app-confirm-light.png" alt="覆盖在 Directory 窗口上的确认胶囊：30 秒后按下 Search，带有“取消”和“现在”按钮，而暂停的 Freefall 伙伴停在 Search 按钮上。" width="600">
</p>

伙伴一眼就能显示 Freefall 正在做什么：

<p align="center">
  <img src="assets/freefall-app-states-dark.png" alt="Freefall 伙伴的七种状态：空闲时跟随你的光标，聆听时显示随你声音变化的圆环，思考时闪烁，工作时有拖尾地飞行，暂停时为琥珀色且静止，出错时抖动一次并显示一条直白消息，完成时已落定并验证。">
</p>

在后台模式下，Freefall 在替换内容之前会检查 Cmd+A 是否选中了整个文本字段。

后台模式针对包中的小型测试应用 `FixtureApp` 进行了端到端测试：Freefall 在其搜索框中输入并按下 Search，通过辅助功能读回的结果标签为“Results for Jev”，且最前面的应用保持不变。

面向脚本和 CI，有一个使用相同技术栈、无界面的无头客户端：

```bash
app/build/freefall-client doctor           # permissions, displays, keyboard layout
app/build/freefall-client connect --brain ws://127.0.0.1:8765 --mode background --target-app FixtureApp
```

Swift 测试离线运行（不捕获、不使用麦克风、不发布输入；如果 `.venv` 存在，有一个测试会在空闲本地端口上从它启动大脑）：

```bash
cd app && ./scripts/test.sh                # use this rather than plain `swift test` with only the Command Line Tools
```

## 供其他代理调用 MCP

`freefall mcp` 通过 stdio 提供 MCP。若使用 HTTP，请将 `FREEFALL_MCP_TOKEN` 设置为用 `openssl rand -hex 32` 生成的随机密钥，启动 `freefall mcp --http 127.0.0.1:8766`，并在对 `http://127.0.0.1:8766/mcp` 的每个请求中发送 `Authorization: Bearer <token>`。把服务商密钥放在启动服务器的环境中。如果客户端找不到 `freefall`，请使用 `command -v freefall` 返回的完整路径。

Claude Code：

```bash
claude mcp add freefall -- freefall mcp
```

Codex（`~/.codex/config.toml`）：

```toml
[mcp_servers.freefall]
command = "freefall"
args = ["mcp"]
```

Cursor（`.cursor/mcp.json`）：

```json
{ "mcpServers": { "freefall": { "command": "freefall", "args": ["mcp"] } } }
```

工具：

| 工具 | 它的作用 |
|---|---|
| `freefall_observe` | 最新的屏幕帧以及标签、模式和任务 |
| `freefall_run_task` | 启动任务（`text`、`mode`，可选 `provider` 和 `decider`）；返回任务 id |
| `freefall_task_status`, `freefall_tasks` | 跟踪单个任务或列出任务 |
| `freefall_act` | 发送命令行，经校验并通过安全闸门 |
| `freefall_decide` | 就当前帧向决策模型提出类型化问题 |
| `freefall_point` | 将一个鼠标步骤（`Click the "Apply" button`）交给可选的指针通道 |
| `freefall_stop` | 停止规划器并取消待处理命令 |
| `freefall_set_mode` | 在空闲时于 `dry-run`、`background`、`drive` 和 `guide` 之间切换 |

在应用已连接的情况下运行 `freefall serve`，MCP 服务器便通过同一个大脑驱动应用。没有应用连接时，它会自行捕获屏幕，且仅在演练模式下运行。

## 使用任意模型

| 服务商字符串 | 用途 |
|---|---|
| `openai:<model>` | OpenAI Responses API，流式 |
| `openai-realtime:<model>` | 通过 WebSocket 的 OpenAI Realtime |
| `anthropic:<model>` | Anthropic Messages API，流式 |
| `gemini:<model>` | Google Gemini，流式 |
| `gemini-live:<model>` | Gemini Live API（输入音频和帧） |
| `gemini-computer-use:<model>` | Gemini Computer Use，操作转换为命令 |
| `openrouter:<model id>` | OpenRouter 上的任意模型，例如 `openrouter:anthropic/claude-haiku-5.5` |
| `deepseek:<model>` | DeepSeek Chat Completions，关闭思考的流式，例如 `deepseek:deepseek-flash`（`deepseek-v4-pro` 无法读取图像） |
| `ollama:<model>`, `lmstudio:<model>`, `vllm:<model>`, `openai-compatible:<model>` | 本地或自托管服务器 |
| `chatgpt:` or `chatgpt:<model>` | 你的 ChatGPT 套餐，无需 API 密钥：运行你安装并登录的 Codex CLI（`codex login`），被限制（无 shell、应用、网络搜索或 MCP 服务器，只读，临时）为只返回命令行的单一工具。在应用中：设置 > 模型 > 使用我的 ChatGPT 套餐 |

决策模型（`--decider`）：`openai:gpt-6-luna`（OpenAI Decisions API）、`structured:<provider string>`（来自上述任意服务商的 JSON 回答）、`jev`（TypeSafe）、`jev:openrouter:typesafe/jev-1.14`（通过 OpenRouter 的 Decisions API 使用 Jev，与规划器使用同一个 OpenRouter 密钥）、`nemotron`（在你自己的 vLLM 或 SGLang 服务器上运行 NVIDIA Nemotron 3.5 Decision 8B，无需密钥，仅文本：不发送帧，安全闸门保留其离线检查作为底线，格式错误或空的回复会改为询问而不是执行，实时模式的 `check` 工具和 MCP 的 `decide` 均不可用；`FREEFALL_NEMOTRON_BASE_URL`，默认 `http://127.0.0.1:8000/v1`）、`local`（离线启发式，在未设置密钥时使用）。

使用 `run --voice` 时，如果语音转文字失败或决策模型无法判断你是否在对它说话，Freefall 会继续监听。在等待第一个请求期间，它会将每种失败报告一次，并指向 `--stt` 或 `--decider`。

使用 `run --voice-file` 时，决策模型会检查你是否在对 Freefall 说话。如果模型没有回答，Freefall 会跳过该语句并继续监听。当文件结束仍没有可接受的请求时，如果转写或决策失败，命令以代码 3 退出；如果只有静音或背景语音，则以代码 1 退出。

按住说话的语音转文字（`--stt`）：默认 `openai:gpt-4o-mini-transcribe`，`deepseek:asr`，`gemini:<model>`，或在本机上运行且无需密钥（见下表）。当模型为 DeepSeek 且未设置 OpenAI 密钥时，`freefall serve` 和应用会自动使用 `deepseek:asr`。

| 模型 | 下载大小 | 说明 |
|---|---|---|
| `parakeet:v3` | 670 MB | 推荐，25 种欧洲语言 |
| `canary:180m-flash` | 580 MB | 英语、法语、德语或西班牙语，通过 `stt_language` 或系统偏好选择 |
| `whisper:small` | 250 MB | 99 种语言，单个词较弱 |
| `whisper:turbo` | 1.1 GB | 99 种语言，在 Intel Mac 上较慢 |

在应用中，可在设置 > 语音下载并选择。从命令行：`freefall speech-model install parakeet:v3`，然后 `freefall serve --stt parakeet:v3`。语音引擎（ONNX Runtime，约 121 MB）随 Freefall.dmg 提供；源码安装会在其 Python 为 3.12 或 3.13 时添加它（`make app`，或 `pip install -e '.[local-stt]'`）。之后不会再安装任何 Python 包：设置 > 语音只会下载模型。使用此处模型时，你的语音留在本机，实时模式保持关闭。文件来自 Hugging Face，固定到特定修订并通过 SHA-256 校验；Handy 已下载的副本会被复用。此后转写完全离线。Parakeet 和 Canary 由 NVIDIA 提供（CC BY 4.0），Whisper 由 OpenAI 提供；ONNX 文件由 istupakov 和 onnx-community 提供。

要删除已下载的模型，运行 `freefall speech-model remove <model>`，例如 `freefall speech-model remove parakeet:v3`。如果 Windows 提示文件正在使用，请关闭使用该模型的程序后重试。模型文件夹删除后，命令会打印 `missing`。

密钥在调用时从环境变量（`OPENAI_API_KEY`、`ANTHROPIC_API_KEY`、`GEMINI_API_KEY`、`OPENROUTER_API_KEY`、`DEEPSEEK_API_KEY`……）读取，绝不写入磁盘。使用其他变量名可加 `--key-env anthropic=MY_CLAUDE_KEY`。见 `.env.example`。

指针通道（可选）：设置 `FREEFALL_POINTER=dexter` 和指向运行中的 Dexter-1 服务器的 `FREEFALL_DEXTER_URL=ws://host:port/ws` 后，规划器可以写 `point "Click the \"Apply\" button"`，由小型指针模型找到目标。它返回的点击、滚动和拖动都经过相同的安全闸门和模式。它只能看到客户端所针对的那一个应用的帧。在 M1 Pro（MLX）上一步约需 0.95 秒；4090 级 GPU 设计目标约为 0.13 秒。`freefall doctor` 会检查连接。指令文本和应用的帧会发送到该服务器：对于远程服务器，请使用 `wss://` 或 SSH 隧道，并设置 `DEXTER_SERVER_KEY`（服务器端）和 `FREEFALL_DEXTER_KEY`（Freefall 端）；除非设置 `FREEFALL_DEXTER_ALLOW_CLEARTEXT=1`，否则发往其他主机的 `ws://` 会被拒绝。

## 为什么它感觉很快

- **连续屏幕，而不是轮流截图。** 屏幕变化时帧会流式传输，因此规划器总能看到最新画面，无需等待捕获步骤。
- **命令逐行派发。** 第一次点击会在模型还在写第二行时就开始执行。
- **快速判断交给决策模型。** 是/否和单选问题交给为此而建的模型，而不是规划器。在一张截图上，五个类型化判断在 OpenAI Decisions API 上耗时 736 毫秒，而 Responses API 输出首个文本耗时 2,619 毫秒（单次运行，不是基准测试）。
- **风险检查与流式传输重叠。** 每条命令在其所在行到达时立即评估，因此安全机制无需等待完整回复。

### 延迟

从松开说话键到第一个被确认的操作，每种各 20 次运行，在 Apple M1 Pro 上离线进行，使用 20 毫秒内确认的模拟应用：

| 请求 | 仅 Freefall（模型立即回答） | 含实测模型耗时 |
|---|---:|---:|
| 即时命令（“scroll down”），无模型 | 23 ms p50，27 ms p95 | 24 ms p50，33 ms p95 |
| 在字段中输入（元素命令） | 46 ms p50，56 ms p95 | 1,232 ms p50，1,408 ms p95 |
| 点击像素（等待安全决策） | 45 ms p50，49 ms p95 | 1,678 ms p50，1,816 ms p95 |

模型会增加其首个 token 的时间：在我们实时运行中，经 OpenRouter 使用 Gemini 3.1 Flash Lite 的中位数为 1.2 秒。像素点击还要等待一次安全决策，在 OpenAI Decisions API 上中位数约 0.4 秒；在普通文本字段中输入一行纯文本则在本地以微秒级检查。不包含语音转文字：请加上你所选语音模型的耗时。实时模式（默认 Gemini Live）在一个会话中听取、观看并回答，不包含在这些数字内。原始运行记录和完整表格：[BENCHMARKS.md](BENCHMARKS.md)，“Push to talk”。

从语音结束到反馈、第一个操作和第一个回答的测量结果：[BENCHMARKS.md](BENCHMARKS.md)。基准测试在无模型、无网络的离线环境运行（`make bench-speed`），页面根据已提交的原始运行记录渲染。

## Freefall 对比

<p align="center">
  <img src="assets/freefall-feature-compare.png" alt="Freefall 与下表两款产品在开源、模型、平台和价格方面的对比。Freefall：MIT，任意模型，macOS，除模型使用费外免费。">
</p>

| | Freefall | OpenAI Skydive | HeyClicky |
|---|---|---|---|
| 开源 | 是，MIT | 否 | 否（存在旧的 MIT 快照） |
| 模型 | 任意：OpenAI、Anthropic、Gemini、OpenRouter、本地 | 仅 OpenAI | 由厂商选择 |
| 平台 | macOS、Windows 和 Linux（Windows 和 Linux 预览中） | macOS | macOS 和 Windows |
| 价格 | 免费，只需支付你的模型使用费 | ChatGPT Pro，每月 $100 起 | 免费档，$20 和 $100 套餐 |

其他产品的信息截至 2026 年 12 月。

## 命令语法

```
move X Y            click X Y [left|right|middle] [xN]     double X Y
drag X1 Y1 X2 Y2    scroll X Y DX DY                        type "text"
press KEY[+KEY]     hold KEY | release KEY                  wait MS
hold mouse [left|right|middle] | release mouse
inspect X Y W H     say "short spoken reply"                done "summary"
task add "..." | task activate ID | task done ID | note "..."
point "Click the \"Apply\" button"   (pointer lane, when configured)
press #N            type #N "text"      focus #N             (accessibility element N)
open "Safari"       open "Downloads"                        (open an app or a folder)
open "https://example.com"   open "mailto:hello@example.com"  (Mac app, web page or mail draft)
point X Y ["label"] | point #N ["label"]                     (Guide mode: show, never act)
circle X Y R        arrow X1 Y1 X2 Y2   highlight X Y W H    clear   (ink on the overlay)
```

**即时命令。** 这些请求会跳过模型：大脑会先匹配它们，并通过相同的安全闸门和模式发送上面的命令行。

| 说出或输入 | 运行 |
|---|---|
| scroll up / down [N]，scroll down a bit | 在指针处（按住说话）或屏幕中心执行 `scroll` |
| next tab，previous tab | `press control+tab`、`press control+shift+tab` |
| zoom in，zoom out | `press cmd+=`、`press cmd+-` |
| press cmd+t，press return | `press ...` |
| click，double click，right click | 松开说话快捷键（默认 ⌃Space）时在指针处执行 |
| type hello，type "see you at 5, ok" | `type "..."`（读起来像任务的文本请加引号） |
| open Safari，open the Downloads folder | `open "..."`：后台模式在不抢占焦点的情况下打开，操控模式将其带到前台，演练模式只检查名称 |
| open example.com，open github.com/trending | Mac 应用会为带有真实顶级域的裸域名补上 `https://` 并在默认浏览器中打开。说出的结尾句号会被丢弃（“Open Amazon.com.”）；像“Open Notes.”这样的应用名仍会打开应用。隐私模式要求使用共享的浏览器。 |
| open mailto:hello@example.com?subject=Hello%20there | 在默认邮件应用中开始一封草稿。仅支持 `subject` 和 `body`。隐私模式拒绝邮件草稿。 |
| again，a little more | 在 15 秒内重复上一次滚动（或其一半） |

在 macOS 上，即使 Mac 使用其他语言，`open` 也可以使用应用的本地化显示名称。在尝试文件名和正在运行的应用之后，Freefall 会检查常用 Applications 文件夹中的名称和捆绑标识符。翻译后的名称绝不会优先于另一个应用的文件名、捆绑标识符或 Info.plist 名称。如果有多个已安装应用在同一层级匹配，则不会打开任何应用：请使用确切的文件名或捆绑标识符。在隐私模式下，`open` 仍然只打开共享的应用，无论你使用它的哪个名称。

坐标是截图像素；执行器将它们映射到屏幕点。当应用限制为单个目标应用时，每轮还会把该应用的无障碍元素列为 `#N`，模型可以按编号操作元素，而不必猜测像素。应用会在操作前再次检查该元素，如有变化则拒绝。

对于使用 0–1000 网格的模型，引导模式会把笔或标记笔画的每个点缩放到截图。它会把框、高亮、椭圆和橡皮擦痕迹的边界裁剪到帧内。如果一条线或箭头的两端落在同一个像素上，引导模式会拒绝它。

## 哪些数据会离开你的电脑

Freefall 运行时，会像其他屏幕代理一样把你的屏幕流式传输给你选择的模型。首次运行时，在发送任何帧之前会有一个屏幕说明这一点：“Freefall 在运行期间会把你的屏幕、你的语音以及你正在使用的应用的文本发送给 <provider>。”你同意一次即可。连接期间，菜单栏会显示什么数据发往哪里：为你工作时显示“屏幕 → OpenAI”，空闲时显示“按需与 OpenAI 共享”，当路由器转发你的请求时显示“OpenRouter（Google 模型）”。

Windows 和 Linux 预览版在终端中也是如此。使用 `--text` 运行时会打印大脑报告的托管服务，并在发送第一帧前等待 Enter；`--yes` 可在命令行上表示同意。同意结果保存在 `~/.freefall/client-consent.json`，如果某次运行提到你尚未接受的服务，它会再次询问。不带 `--text` 的运行只检查连接，不发送任何帧。`--fake` 发送测试图像，绝不会发送你的屏幕，也不会询问。

| 内容 | 整个屏幕（默认） | 隐私模式（单个应用） |
|---|---|---|
| 屏幕帧 | 你所使用显示器上的每个窗口 | 仅该应用的窗口，其余为黑色 |
| 语音 | 在你按住说话快捷键（默认 ⌃Space）期间，或实时模式开启期间始终如此 | 相同 |
| 无障碍文本 | 正在操作的应用；绝不包含密码框 | 仅该应用；绝不包含密码框 |

| 接收方 | 内容 | 频率 |
|---|---|---|
| 你的模型（OpenRouter、OpenAI、Anthropic、Google、DeepSeek） | 最新帧、任务、无障碍文本、你为正在使用的应用写的说明 | 每个规划轮次一次 |
| 实时模型（默认 Google，或 OpenAI） | 语音和屏幕 | 实时模式开启期间：你说话时约每秒 1 帧 |
| DeepSeek（若它是你的模型）、未保存 OpenAI 密钥且未选择本机语音模型时 | 按住说话的音频 | 每次按住说话 |
| OpenAI（若保存了其密钥） | 按住说话的音频（除非选择了本机语音模型）；用于安全检查的操作和帧 | 每次按住说话；每次点击或输入文本 |

本地模型会把一切留在你的 Mac 上。设置 > 隐私可在整个屏幕和隐私模式之间切换。

## 安全

Freefall 为你操作且不挡你的路，你随时可以停止它：

- **应用默认使用后台模式。** 它在你的应用中操作，而你的指针保持不动。演练（只规划，不发布任何内容）和操控（真实的鼠标和键盘，需在设置中主动开启）都只需一键切换。除非传入 `--live` 并确认，命令行保持演练。
- **只在你无法撤销的操作前询问。** 发送消息或邮件、删除、购买和付款以及输入凭据前会先询问，退出应用以及关闭窗口或标签页也是如此。设置 > 安全可关闭这些确认；退出应用以及关闭窗口或标签页仍会询问。
- **连按两次 Esc 停止一切。** 在一秒内按两次；按住的键会被释放。如果无法监听此操作，`--live` 会拒绝启动。
- **你的输入优先。** 在 CLI 以及应用的操控和演练模式下，移动鼠标或输入会停止代理。在后台模式下，它操作时你可以在其他应用中继续工作，连按两次 Esc 仍会停止它。使用游戏手柄、头部指针或其他辅助指针时，请将设置 > 安全 > 指针容差设为辅助：指针漂移不再被视为接管，但有意移动、点击或按键仍会接管。
- **密码不会外泄。** 密码框和安全字段的值绝不会被读取或发送。
- **无遥测。** 计时日志保留在你的机器上 `runs/` 下。帧只发送给你选择的服务商；如果这不可接受，请使用本地模型。
- **MCP 保持本地。** HTTP 绑定到 `127.0.0.1` 并需要 bearer token。任何拥有该 token 的人都可以使用同一个大脑并查看屏幕图像。请只与受信任的客户端共享。

请私下报告漏洞；见 [SECURITY.md](SECURITY.md)。

## 常见问题

**我需要 API 密钥吗？** 试用不需要：演示模型是脚本化的，可离线运行；通过 Ollama 使用本地模型也不需要密钥。真正使用时，一个 OpenRouter 密钥就能使用大多数模型；OpenAI、Anthropic 和 Gemini 的密钥可直接使用。

**我的密钥到哪里去了？** 应用将密钥保存在你的登录钥匙串中，并只把大脑需要的密钥（你模型的密钥、实时模型的密钥以及用于语音的 OpenAI 密钥）作为该进程的环境变量传给它启动的大脑。你自己启动的大脑和命令行则从你的环境变量读取。密钥绝不会写入文件或日志，服务商错误中回显的密钥在显示或记录前会被清除。

**我的 Ollama 兼容端点需要 Bearer 密钥。** 在启动大脑的进程环境中设置 `OLLAMA_API_KEY`，并在大脑配置（`~/.config/freefall/config.toml`）中设置网关的 URL：

```toml
[base_urls]
ollama = "http://127.0.0.1:12345/v1"
```

将示例 URL 替换为你的网关 URL；对于其他主机上的网关，请使用 HTTPS。密钥只会发送到该地址，`openai-compatible:<model>` 保留自己的 `OPENAI_COMPATIBLE_API_KEY`。要从其他变量读取密钥，请在 `[keys]` 下命名它，例如 `ollama = "OPENAI_COMPATIBLE_API_KEY"`。Freefall.app 启动的大脑只会获得应用中保存的密钥，而应用目前还没有 Ollama 密钥字段：请使用你自己启动的大脑，并在设置 > 大脑中关闭“自动启动大脑”。

**如何接入自定义 HTTP 接口或自建网关？** 在应用中打开 设置 > 模型，把「提供商和模型」设为 **自定义 API**，然后填写：

- **基础 URL**：任何兼容 OpenAI 的 HTTP 接口地址，例如 `https://your-gateway/v1` 或本机服务 `http://127.0.0.1:8000/v1`（仅本机地址允许 `http://`，其他主机请使用 HTTPS，且 URL 不能包含用户名或密码）。
- **模型 ID**：该接口提供的模型名称，例如 `gpt-4o-mini`。
- **API 密钥**（可选）：如需鉴权，在「API 密钥」中选择 `OPENAI_COMPATIBLE_API_KEY` 并粘贴；它保存在登录钥匙串中，只随启动的大脑进程传递。本机或无需鉴权的服务可以留空。

基础 URL 会以 `FREEFALL_OPENAI_COMPATIBLE_BASE_URL` 传给应用启动的大脑，请求发往 `<基础 URL>/chat/completions`，屏幕和语音会发送到该地址（非本机地址会在首次共享前的披露中明确列出）。你也可以不用应用，在 `~/.config/freefall/config.toml` 中配置：

```toml
[base_urls]
openai-compatible = "https://your-gateway/v1"
```

并用 `--provider openai-compatible:<model>` 启动。

**可以用中文说即时指令吗？** 可以。无需模型和密钥的即时指令支持简体中文，例如：`向下滚动`、`向上滚动 3 格`、`向下滚动一页`/`半页`、`向下翻页`、`下一页`/`上一页`、`下一个标签页`、`放大`/`缩小`、`打开 Safari`、`打开下载文件夹`、`输入你好`、`点击`/`双击`/`右击`、`再滚一点`/`再来一次`/`继续滚动`，以及浏览器中的 `查找`、`返回`、`刷新`、`新建标签页` 和全局的 `撤销`。整句带有「并」「然后」等任务描述时会交给模型处理。语音识别语言可在 设置 > 语音 > 语言 选择「中文」。

**什么会离开我的 Mac？** Freefall 运行时的整个屏幕（隐私模式下为单个应用的窗口）、你按住说话快捷键（默认 ⌃Space）期间或实时模式开启期间的语音，以及你正在使用的应用的文本，都会发送给你选择的服务商。见[哪些数据会离开你的电脑](#哪些数据会离开你的电脑)。没有遥测。如果不希望任何数据离开机器，请选择本地模型。

**它会接管我的鼠标吗？** 仅在操控模式下，而且你必须在设置中允许。演练不发布任何内容，后台模式在你的应用中操作而你的指针保持不动。在所有模式下，连按两次 Esc 都会停止一切。

**`freefall models` 中的 `network (cache write failed)` 是什么意思？** 列表是新的，但 Freefall 无法将其保存以供离线使用。检查已配置的 `data_dir` 下的 `catalog` 文件夹是否可写，然后使用 `--refresh` 重试。

**我需要 Xcode 吗？** 不需要。命令行工具即可构建和测试所有内容。

**应用说找不到它的大脑。** 在 Freefall 文件夹中运行 `make app`（它会记录大脑所在位置），然后点击重试。`make doctor` 会解释其他缺失的内容。

**Windows 或 Linux？** 可以，但为预览版。在 Mac 应用之外，v0.3.0 还提供 Windows 安装程序（MSI，尚未签名）和 Linux AppImage（X11 和 Wayland），位于[发布页面](https://github.com/walidboulanouar/freefall/releases/latest)。在两者上，在你同意所列服务之前不会捕获或发送任何内容。两者仍需要在真实机器上接受更多测试，因此可能会有粗糙之处，请报告你发现的问题。

<a id="intel-mac"></a>**Intel Mac？** 不受支持，也未经测试；Freefall 会直接说明，而不是运行失败。`Freefall-macOS.dmg` 仅为 Apple 芯片构建。源码安装（`make app`）会停在 `cryptography` 包：自 49 版起它不再为 Intel Mac 提供预构建 wheel，因此 pip 会尝试构建它，这就需要 Rust 工具链和 OpenSSL 3（macOS 只自带 LibreSSL）。Freefall 不会固定使用较旧的 `cryptography`，因为那些版本存在已知的安全公告。若仍想尝试，风险自负：使用 [rustup](https://rustup.rs) 安装 Rust，并安装 OpenSSL 3（例如 Homebrew 的 `openssl@3` 公式），然后运行 `export OPENSSL_DIR="$(brew --prefix openssl@3)"` 和 `make app`（[cryptography 安装文档](https://cryptography.io/en/latest/installation/#building-cryptography-on-macos)有详细说明）。其他部分在 Intel Mac 上可能仍无法工作。

## 路线图

- 已签名并公证的应用下载，让你无需自己构建应用。
- MCP 服务器：更多工具和远程大脑。
- 更多服务商和决策后端。
- 发布跨模型的延迟基准测试。

## 贡献

欢迎提交 Pull Request。测试离线运行，无网络、无真实输入。阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 了解设置方法以及确保在他人机器上安全运行的规则。

**我们如何审查贡献。** 每项更改在合入前都由维护者审查。自 2026 年 12 月 15 日起，外部 Pull Request 不会按原样合并：我们会把更改连同其测试移植到我们自己的代码树中，在提交中注明该 Pull Request，并将其作者添加为共同作者。除非 `make ci` 通过（所有测试离线运行、密钥扫描、依赖审计、工作流策略），否则不会合入。安全闸门仍会在发送、删除、购买、付款和凭据操作前询问，没有回答就视为不同意。详情见 [CONTRIBUTING.md](CONTRIBUTING.md#how-we-review-contributions)。

```bash
make test                     # Python tests, then Swift tests (CI runs the same on macOS)
```

## 许可证

MIT。见 [LICENSE](LICENSE)。

可选指针通道会与 Steelman Labs 的 [Dexter-1 0.8B](https://huggingface.co/SteelmanLabs/Dexter-1-0.8B) 通信，其模型和[服务器代码](https://github.com/Steelman-Labs/dexter)均采用 Apache 2.0 许可。两者均不捆绑；你需要自行运行服务器。
