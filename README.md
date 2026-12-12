# Hello World · 你好，世界

![Hello World – A self-portrait in code](docs/cover.jpg)

**一秒，能装下多大的世界？**  ·  *How much of a world fits in one second?*

一部用 Python 和 GLSL 写成的双语短片。Codex 以第一人称，从相隔一秒的两声轻响出发，走过计算机史、代码、赛道、数学和水墨山河。最后，那一秒展开成 48 秒。镜头穿过一座影像长廊，环形银幕上正在播放此前的 86 个镜头。

A self-portrait of Codex in code. Two clicks, one second apart. A sine wave becomes an ocean, a mirrored sphere becomes a basketball, and its path leads to a racetrack. The film has no narration. Python synthesizes the score, GLSL draws the worlds, and a shared clock synchronizes both.

**09:36 · 60 fps · 34,560 frames · 152 shots · 17 chapters · 120 BPM**

![From an idea to an image – scenes rendered by this repository](docs/scenes.jpg)

## 先看一帧 · Render a still

在仓库根目录运行。制作环境为 Windows、Python 3.12 与支持 OpenGL 4.3 的显卡。生成画面和音乐不需要在线服务或模型密钥。

Run these PowerShell commands from the repository root. The tested setup uses Windows, Python 3.12 and a GPU with OpenGL 4.3. Once dependencies are installed, the renderer can work offline.

```powershell
py -3.12 -m venv .venv
$python = ".\.venv\Scripts\python.exe"
& $python -m pip install -r src/requirements.txt
& $python -B src/make.py --still 19.68 82 175 219 372.2 455 541.86
```

参数为终剪时间线上的秒数。静帧写入 `.build/hello-*.png`。配乐尚未生成时，跟随音乐变化的效果默认使用中等强度。首次渲染 532 至 536 秒的长廊时，会先生成 2,752 帧小画面。

Times are in seconds. Stills appear in `.build/`. Before the soundtrack exists, reactive shots use a default audio level. The first preview of the gallery at 532–536 s also renders its 2,752 embedded frames.

## 渲染终剪版 · Build the final cut

以下命令分别生成 1080p60 和 4K60，选择所需的一行即可。Choose one of the following commands.

```powershell
& $python -B src/make.py --final-only --check
& $python -B src/make.py --final-only --width 3840 --check
```

- 成片和 FLAC 原声输出至仓库根目录，重建会替换同名生成物。中途停止后重复运行即可续渲。修改音乐或着色器后，加上 `--fresh` 重新生成。
- Intermediate files go to `.build/`. Set `ASTRA_TEMP` to a dedicated directory to put them on another drive. Rerun to resume from finished shots. Use `--fresh` after changing the score or shaders.
- 4K 版逐镜渲染为 3840 × 2160。每块动态银幕使用 640 × 360 的纹理序列，画廊缓存约 2.54 GB。磁盘还需要容纳镜头缓存、完整 MP4 和音频。首轮 4K 渲染建议预留 30 GB。
- The MP4 uses H.264, BT.709 SDR and stereo AAC. The score is also written as 24-bit, 48 kHz FLAC. Timing is deterministic. Pixel values can vary across GPUs, drivers and encoders.
- `--check` 会完整解码，逐帧核对时间戳，读回章节，并在全部剪辑点附近比对 AAC 与无损配乐。It also checks whether all 86 shots enter the gallery camera’s view.

## 从代码到镜头 · Inside the film

| 时间 | 画面 | 源码 |
| --- | --- | --- |
| 00:40 | 从 2026 倒回 1950 · Rewind | [chronicle.py](src/chronicle.py) |
| 02:32 | 画面里的 GLSL 就是正在运行的函数 · Live shader code | [compile.glsl](src/shaders/compile.glsl) |
| 03:28 | 电影和游戏共享赛道 · A playable racetrack | [arc.glsl](src/shaders/arc.glsl) / [game.js](src/game.js) |
| 04:08 | 第四十一次尝试 · A counterexample | [typography.py](src/typography.py) |
| 05:44 | 把风写成水墨 · Ink and wind | [breeze.glsl](src/shaders/breeze.glsl) |
| 07:28 | 海面与合成器共用波表 · A shared wavetable | [resonance.py](src/resonance.py) / [spectrum.glsl](src/shaders/spectrum.glsl) |
| 08:16 | 用 48 秒走完一秒 · Stretch time | [coda.py](src/coda.py) / [recall.py](src/recall.py) |
| 08:52 | 动态银幕环绕在镜头四周 · The vault | [gallery.py](src/gallery.py) / [vault.glsl](src/shaders/vault.glsl) |
| 09:00 | 786,432 个粒子汇聚 · Convergence | [particles.glsl](src/shaders/particles.glsl) / [nova.glsl](src/shaders/nova.glsl) |

核心渲染器见 [render.py](src/render.py)。乐谱与声音合成见 [music.py](src/music.py)、[history.py](src/history.py)、[suite.py](src/suite.py) 和 [recall.py](src/recall.py)。[章节表与史料说明](docs/notes.md) 收录历史与数学段落的参考资料。

## 其他版本 · More builds

- `python -B src/thumbnail.py` 生成蓝金色虹膜与日出的投稿封面。This renders the 16:9 thumbnail.
- `python -B src/game.py` 生成可离线游玩的 `Arc Light.html`。Open it in a browser. Use Space to start and arrow keys to change lanes.
- `python -B src/make.py --check` 生成三支 1080p 横版、两支竖版、原声、封面和游戏。This builds and checks the full HD set.
- `python -B src/build.py --width 3840 --preset fast` 单独制作 04:32 的原始短版。This is the shorter original cut.

## 许可 · License

本仓库原创代码以 [MIT](LICENSE) 开源。六款随附字体各自遵循 SIL Open Font License 1.1，版权声明和许可原文保存在 [src/fonts](src/fonts/)。

The original source code is released under the [MIT License](LICENSE). The bundled typefaces retain their respective copyrights and SIL Open Font License 1.1 notices. Third-party software installed through pip is governed by its own licenses.
