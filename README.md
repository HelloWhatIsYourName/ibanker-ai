# ibanker-ai

Local-first AI research assistant skeleton for investment research.

This first sprint focuses on the runnable core:

- import text, transcript, and optional PDF material;
- store research material in local SQLite;
- ask citation-backed questions against local material;
- generate a simple opportunity/risk digest;
- open a minimal local web UI.

It intentionally does not yet include LLM API calls, ASR, Bilibili polling, market data, WeChat push, or trading integration. Those are extension points after the local core is stable.

## Quick Start

```bash
python -m pip install -e .
ra ingest text path/to/article.txt
ra ingest transcript path/to/video_transcript.txt
ra ask "最近哪些人提到了机器人？"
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
