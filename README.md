# ibanker-ai

本地优先的 AI 投研助理。当前版本已经支持资料入库、B站音频下载、Whisper 转写、SQLite 本地语料库、DeepSeek 总结、本地问答、简报和简单网页。

新手请先看：

- [文档导航](docs/README.md)
- [小白部署指南](docs/01-小白部署指南.md)
- [B站视频转写指南](docs/03-B站视频转写指南.md)
- [常见问题排查](docs/05-常见问题排查.md)

## Quick Start

```bash
source .venv/bin/activate
python -m pip install -e ".[pdf,transcribe]"
ra ingest text path/to/article.txt
ra ingest transcript path/to/video_transcript.txt
ra ingest audio path/to/audio.mp3
ra ingest bilibili --cookies-from-browser safari "https://www.bilibili.com/video/BVxxxx"
ra ask "最近哪些人提到了机器人？"
ra ask --llm "总结当前资料的机会、风险和操作建议"
ra digest
ra web
```

Then open:

```text
http://127.0.0.1:8765
```

## PDF Support

PDF parsing is optional:

```bash
python -m pip install -e ".[pdf]"
ra ingest pdf path/to/report.pdf
```

## Bilibili And Audio Transcription

Install optional dependencies on the Mac:

```bash
python -m pip install -e ".[transcribe]"
```

Then run:

```bash
ra ingest audio path/to/audio.mp3
ra ingest bilibili "https://www.bilibili.com/video/BVxxxx"
ra ingest bilibili --cookies-from-browser safari "https://www.bilibili.com/video/BVxxxx"
```

The B站 command uses `yt-dlp` to download audio and `mlx-whisper` to transcribe it on Apple Silicon. Some B站 videos may require browser cookies or manual download; in that case, download the audio/video yourself and use `ra ingest audio`.

If B站 returns `HTTP Error 412: Precondition Failed`, log into B站 in Safari or Chrome, then retry with:

```bash
ra ingest bilibili --cookies-from-browser safari "https://www.bilibili.com/video/BVxxxx"
ra ingest bilibili --cookies-from-browser chrome "https://www.bilibili.com/video/BVxxxx"
```

For a fast smoke test, use the tiny model:

```bash
ra ingest audio path/to/audio.mp3 --model mlx-community/whisper-tiny
```

If `mlx-whisper` reports `No Metal device available`, run the command from a normal macOS terminal session. Headless or sandboxed sessions may not expose the Apple GPU/Metal device.

## DeepSeek API

The project reads DeepSeek credentials from shell environment variables or a local `.env` file. `.env` is ignored by git.

```bash
cp .env.example .env
# fill DEEPSEEK_API_KEY in .env
ra llm "用三点总结机器人行业的机会和风险"
ra ask --llm "最近机器人板块的机会和风险是什么？"
```

Supported variables:

```text
DEEPSEEK_API_KEY=
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_CA_BUNDLE=
```

### SSL Certificate Errors

If DeepSeek calls fail with `CERTIFICATE_VERIFY_FAILED` or `self-signed certificate in certificate chain`, the request did not reach the API successfully. Fix the local certificate chain first.

For the python.org macOS installer, run the certificate installer once:

```bash
open "/Applications/Python 3.14/Install Certificates.command"
```

If your network uses a proxy or security product that injects a custom root certificate, export that root certificate as a PEM file and set:

```bash
DEEPSEEK_CA_BUNDLE=/absolute/path/to/proxy-root-ca.pem
```

## Development

Run tests:

```bash
PYTHONPATH=src python -m unittest discover -v
```


## Data

By default, local data is stored in:

```text
data/ibanker.db
```

`data/` is ignored by git.
