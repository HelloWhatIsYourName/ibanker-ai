from __future__ import annotations

import argparse
from pathlib import Path

from ibanker_ai.config import load_deepseek_config
from ibanker_ai.digest import build_digest
from ibanker_ai.ingest import (
    MissingPdfDependencyError,
    ingest_pdf_file,
    ingest_text_file,
    ingest_transcript_file,
    ingest_transcription_result,
)
from ibanker_ai.llm import DeepSeekClient, LLMRequestError
from ibanker_ai.media import MissingDownloaderError, download_bilibili_audio
from ibanker_ai.query import answer_question, answer_question_with_llm
from ibanker_ai.storage import ResearchStore
from ibanker_ai.transcribe import MissingTranscriptionDependencyError, transcribe_audio_file
from ibanker_ai.web import serve


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ra", description="ibanker-ai local research assistant")
    parser.add_argument("--data-dir", default="data", help="Directory for local SQLite data")

    subparsers = parser.add_subparsers(dest="command", required=True)

    ingest = subparsers.add_parser("ingest", help="Import research material")
    ingest_subparsers = ingest.add_subparsers(dest="kind", required=True)

    text = ingest_subparsers.add_parser("text", help="Import a UTF-8 text or markdown file")
    text.add_argument("path")
    text.add_argument("--title", default=None)

    transcript = ingest_subparsers.add_parser("transcript", help="Import a video transcript text file")
    transcript.add_argument("path")
    transcript.add_argument("--title", default=None)

    audio = ingest_subparsers.add_parser("audio", help="Transcribe and import a local audio file")
    audio.add_argument("path")
    audio.add_argument("--title", default=None)
    audio.add_argument("--model", default="mlx-community/whisper-large-v3-turbo")

    bilibili = ingest_subparsers.add_parser("bilibili", help="Download B站 audio, transcribe, and import")
    bilibili.add_argument("url")
    bilibili.add_argument("--title", default=None)
    bilibili.add_argument("--model", default="mlx-community/whisper-large-v3-turbo")
    bilibili.add_argument(
        "--cookies-from-browser",
        default="",
        help="Browser cookie source for yt-dlp, for example safari or chrome",
    )

    pdf = ingest_subparsers.add_parser("pdf", help="Import a PDF file when pypdf is installed")
    pdf.add_argument("path")
    pdf.add_argument("--title", default=None)

    ask = subparsers.add_parser("ask", help="Ask a question against local materials")
    ask.add_argument("--llm", action="store_true", help="Use DeepSeek to synthesize the local citations")
    ask.add_argument("question")

    digest = subparsers.add_parser("digest", help="Generate a local opportunity/risk digest")
    digest.add_argument("--limit", type=int, default=10)

    llm = subparsers.add_parser("llm", help="Send a prompt to DeepSeek")
    llm.add_argument("prompt")
    llm.add_argument("--system", default="你是一个严谨的投研助理。回答时区分事实、推断和建议。")

    web = subparsers.add_parser("web", help="Start the minimal local web UI")
    web.add_argument("--host", default="127.0.0.1")
    web.add_argument("--port", type=int, default=8765)

    return parser


def run(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    store = ResearchStore(Path(args.data_dir) / "ibanker.db")

    if args.command == "ingest":
        return _run_ingest(args, store)
    if args.command == "ask":
        if args.llm:
            client = _make_deepseek_client()
            if client is None:
                return 2
            try:
                answer = answer_question_with_llm(store, args.question, client=client)
            except LLMRequestError as exc:
                print(str(exc))
                return 2
        else:
            answer = answer_question(store, args.question)
        print(answer.text)
        for citation in answer.citations:
            print(f"- 来源：{citation.title} [{citation.locator}] {citation.snippet}")
        return 0
    if args.command == "digest":
        items = build_digest(store, limit=args.limit)
        if not items:
            print("没有生成简报条目。请先导入材料。")
            return 0
        for item in items:
            print(f"[{item.category}] P{item.priority} {item.title}")
            print(f"原因：{item.reason}")
            for citation in item.citations:
                print(f"- 来源：{citation.title} {citation.snippet}")
        return 0
    if args.command == "llm":
        client = _make_deepseek_client()
        if client is None:
            return 2
        try:
            print(client.complete(args.prompt, system_prompt=args.system))
        except LLMRequestError as exc:
            print(str(exc))
            return 2
        return 0
    if args.command == "web":
        serve(store, host=args.host, port=args.port)
        return 0
    return 1


def _run_ingest(args: argparse.Namespace, store: ResearchStore) -> int:
    try:
        if args.kind == "text":
            document = ingest_text_file(args.path, title=args.title)
        elif args.kind == "transcript":
            document = ingest_transcript_file(args.path, title=args.title)
        elif args.kind == "audio":
            audio_path = Path(args.path)
            result = transcribe_audio_file(audio_path, model=args.model)
            document = ingest_transcription_result(
                result,
                title=args.title or audio_path.stem,
                source_type="audio",
                source_ref=str(audio_path),
            )
        elif args.kind == "bilibili":
            media = download_bilibili_audio(
                args.url,
                output_dir=Path(args.data_dir) / "media",
                cookies_from_browser=args.cookies_from_browser,
            )
            result = transcribe_audio_file(media.audio_path, model=args.model)
            document = ingest_transcription_result(
                result,
                title=args.title or media.audio_path.stem,
                source_type="bilibili",
                source_ref=args.url,
            )
        elif args.kind == "pdf":
            document = ingest_pdf_file(args.path, title=args.title)
        else:
            raise ValueError(f"Unsupported ingest kind: {args.kind}")
    except MissingPdfDependencyError as exc:
        print(str(exc))
        return 2
    except (FileNotFoundError, MissingDownloaderError, MissingTranscriptionDependencyError) as exc:
        print(str(exc))
        return 2

    store.add_document(document)
    print(f"已入库：{document.title} ({document.doc_id})")
    return 0


def _make_deepseek_client() -> DeepSeekClient | None:
    config = load_deepseek_config()
    if not config.api_key:
        print("缺少 DEEPSEEK_API_KEY。请在 shell 环境或本地 .env 中配置。")
        return None
    return DeepSeekClient(config=config)


def main() -> None:
    raise SystemExit(run())


if __name__ == "__main__":
    main()
