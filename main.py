#!/usr/bin/env python3
"""
EBookReaderAgent - CLI Entry Point
AI-powered eBook reader and analyzer

Usage:
    python main.py book.pdf --info
    python main.py book.pdf --analyze
    python main.py book.pdf --takeaways
    python main.py book.pdf --chapter 1
    python main.py book.pdf --question "What is the main theme?"
    python main.py book.pdf --quotes
    python main.py --streamlit
    python main.py --web
"""
import argparse
import json
import sys
import os

from agent import EBookReaderAgent
from config import OUTPUT_FOLDER


def print_header():
    """Print CLI header"""
    print("\n" + "=" * 60)
    print("  EBookReaderAgent - AI-Powered eBook Analyzer")
    print("  Day 98 of #100DaysOfAI-Agents")
    print("=" * 60 + "\n")


def print_section(title: str):
    """Print section header"""
    print(f"\n{'─' * 50}")
    print(f"  {title}")
    print(f"{'─' * 50}\n")


def save_output(data: str, output_path: str):
    """Save output to file"""
    # Ensure output directory exists
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    # Determine full path
    if not os.path.isabs(output_path):
        output_path = os.path.join(OUTPUT_FOLDER, output_path)

    # Determine format
    if output_path.endswith('.json'):
        with open(output_path, 'w', encoding='utf-8') as f:
            if isinstance(data, dict):
                json.dump(data, f, indent=2, ensure_ascii=False)
            else:
                json.dump({"content": data}, f, indent=2, ensure_ascii=False)
    else:
        with open(output_path, 'w', encoding='utf-8') as f:
            if isinstance(data, dict):
                f.write(json.dumps(data, indent=2, ensure_ascii=False))
            else:
                f.write(str(data))

    print(f"\nOutput saved to: {output_path}")


def run_cli(args):
    """Run CLI interface"""
    print_header()

    # Initialize agent
    agent = EBookReaderAgent(llm_provider=args.llm)

    # Load book
    print(f"Loading: {args.file}")
    result = agent.load_book(args.file)

    if not result['success']:
        print(f"Error: {result['error']}")
        sys.exit(1)

    print("Book loaded successfully!\n")

    output_data = None

    # Handle commands
    if args.info:
        print_section("Book Information")
        info_result = agent.get_book_info()
        if info_result['success']:
            info = info_result['info']
            print(f"Title: {info['title']}")
            print(f"Author: {info['author']}")
            print(f"Type: {info['file_type']}")
            print(f"Pages: {info['total_pages']}")
            print(f"Words: {info['total_words']:,}")
            print(f"Chapters: {info['num_chapters']}")
            print(f"Reading Time: {info['reading_time']}")

            print("\nChapters:")
            for ch in info['chapters']:
                print(f"  {ch['number']}. {ch['title']} ({ch['word_count']:,} words)")

            output_data = info

    elif args.analyze:
        print_section("Full Book Analysis")
        print("Analyzing book... (this may take a few minutes)")
        result = agent.analyze_book(
            include_summaries=True,
            include_takeaways=True,
            include_quotes=True
        )
        if result.success:
            print(result.data['full_analysis'])
            output_data = result.data
        else:
            print(f"Error: {result.error}")

    elif args.takeaways:
        print_section("Key Takeaways")
        print(f"Extracting {args.num_takeaways} key takeaways...")
        result = agent.get_key_takeaways(args.num_takeaways)
        if result.success:
            print(result.data['takeaways'])
            output_data = result.data
        else:
            print(f"Error: {result.error}")

    elif args.chapter:
        print_section(f"Chapter {args.chapter} Summary")
        print(f"Summarizing chapter {args.chapter}...")
        result = agent.summarize_chapter(args.chapter)
        if result.success:
            print(f"\nChapter: {result.data['chapter_title']}\n")
            print(result.data['summary'])
            output_data = result.data
        else:
            print(f"Error: {result.error}")

    elif args.summarize:
        print_section("All Chapter Summaries")
        print("Summarizing all chapters... (this may take a while)")
        result = agent.summarize_all_chapters()
        if result.success:
            for chapter_data in result.data:
                print(f"\n{'=' * 40}")
                print(f"Chapter {chapter_data['chapter_number']}: {chapter_data['chapter_title']}")
                print("=" * 40)
                if 'summary' in chapter_data:
                    print(chapter_data['summary'])
                else:
                    print(f"Error: {chapter_data.get('error', 'Unknown error')}")
            output_data = result.data
        else:
            print(f"Error: {result.error}")

    elif args.question:
        chapter_info = f" (Chapter {args.question_chapter})" if args.question_chapter else ""
        print_section(f"Q&A{chapter_info}")
        print(f"Question: {args.question}")
        print("\nProcessing...")
        result = agent.ask_question(args.question, args.question_chapter)
        if result.success:
            print(f"\nAnswer:\n{result.data['answer']}")
            output_data = result.data
        else:
            print(f"Error: {result.error}")

    elif args.quotes:
        print_section("Important Quotes")
        print(f"Extracting {args.num_quotes} quotes...")
        result = agent.get_important_quotes(args.num_quotes)
        if result.success:
            print(result.data['quotes'])
            output_data = result.data
        else:
            print(f"Error: {result.error}")

    else:
        # Default: show info
        print("No action specified. Use --help to see available options.")
        print("Showing book info by default:\n")
        info_result = agent.get_book_info()
        if info_result['success']:
            info = info_result['info']
            print(f"Title: {info['title']}")
            print(f"Author: {info['author']}")
            print(f"Chapters: {info['num_chapters']}")
            print(f"Reading Time: {info['reading_time']}")

    # Save output if requested
    if args.output and output_data:
        save_output(output_data, args.output)

    # Cleanup
    agent.cleanup()


def run_streamlit():
    """Run Streamlit UI"""
    print_header()
    print("Starting Streamlit UI...")
    print("Open your browser at: http://localhost:8501\n")

    try:
        import subprocess
        subprocess.run([sys.executable, "-m", "streamlit", "run", "streamlit_app.py"])
    except ImportError:
        print("Error: Streamlit not installed. Run: pip install streamlit")
        sys.exit(1)


def run_web():
    """Run FastAPI web interface"""
    print_header()
    print("Starting FastAPI Web Interface...")
    print("Open your browser at: http://localhost:8000\n")

    try:
        import uvicorn
        uvicorn.run("web_app:app", host="0.0.0.0", port=8000, reload=True)
    except ImportError:
        print("Error: FastAPI/Uvicorn not installed. Run: pip install fastapi uvicorn")
        sys.exit(1)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="EBookReaderAgent - AI-Powered eBook Analyzer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py book.pdf --info              Show book information
  python main.py book.pdf --analyze           Full book analysis
  python main.py book.pdf --takeaways         Get key takeaways
  python main.py book.pdf --chapter 1         Summarize chapter 1
  python main.py book.pdf --summarize         Summarize all chapters
  python main.py book.pdf --question "..."    Ask a question
  python main.py book.pdf --quotes            Extract important quotes
  python main.py --streamlit                  Start Streamlit UI
  python main.py --web                        Start FastAPI Web UI
        """
    )

    # Positional argument (optional for --streamlit and --web)
    parser.add_argument(
        'file',
        nargs='?',
        help='Path to PDF/ePub file or URL'
    )

    # UI options
    parser.add_argument(
        '--streamlit',
        action='store_true',
        help='Start Streamlit UI'
    )
    parser.add_argument(
        '--web',
        action='store_true',
        help='Start FastAPI Web Interface'
    )

    # Analysis options
    parser.add_argument(
        '--info',
        action='store_true',
        help='Show book information'
    )
    parser.add_argument(
        '--analyze',
        action='store_true',
        help='Full book analysis'
    )
    parser.add_argument(
        '--takeaways',
        action='store_true',
        help='Extract key takeaways'
    )
    parser.add_argument(
        '--num-takeaways',
        type=int,
        default=10,
        help='Number of takeaways (default: 10)'
    )
    parser.add_argument(
        '--summarize',
        action='store_true',
        help='Summarize all chapters'
    )
    parser.add_argument(
        '--chapter',
        type=int,
        help='Summarize specific chapter number'
    )
    parser.add_argument(
        '--question',
        type=str,
        help='Ask a question about the book'
    )
    parser.add_argument(
        '--question-chapter',
        type=int,
        help='Chapter to focus on for the question'
    )
    parser.add_argument(
        '--quotes',
        action='store_true',
        help='Extract important quotes'
    )
    parser.add_argument(
        '--num-quotes',
        type=int,
        default=10,
        help='Number of quotes (default: 10)'
    )

    # Output options
    parser.add_argument(
        '--output', '-o',
        type=str,
        help='Save output to file (supports .txt and .json)'
    )
    parser.add_argument(
        '--llm',
        type=str,
        choices=['gemini', 'openai'],
        help='LLM provider to use'
    )

    args = parser.parse_args()

    # Handle UI modes
    if args.streamlit:
        run_streamlit()
        return

    if args.web:
        run_web()
        return

    # Require file for CLI operations
    if not args.file:
        parser.print_help()
        print("\nError: Please provide a file path or URL, or use --streamlit/--web")
        sys.exit(1)

    # Run CLI
    run_cli(args)


if __name__ == "__main__":
    main()
