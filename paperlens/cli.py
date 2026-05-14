#!/usr/bin/env python3
"""
PaperLens CLI - Lightweight Scientific Literature Intelligent Analysis Engine
轻量级科研文献智能分析引擎

A zero-dependency command-line tool for analyzing scientific papers.
"""

import argparse
import sys
import os
from pathlib import Path
from typing import Optional, List

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from paperlens import __version__
from paperlens.config import PaperLensConfig, ConfigManager, init_config
from paperlens.analyzer import PaperAnalyzer, AnalysisResult
from paperlens.report import ReportGenerator, ReportConfig
from paperlens.parser import ParserFactory


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser"""
    parser = argparse.ArgumentParser(
        prog="paperlens",
        description="📄 PaperLens - Lightweight Scientific Literature Intelligent Analysis Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze a PDF paper
  paperlens analyze paper.pdf
  
  # Analyze with JSON output
  paperlens analyze paper.pdf --format json --output report.json
  
  # Quick analysis
  paperlens quick paper.pdf
  
  # Batch analyze multiple files
  paperlens batch *.pdf --output-dir ./reports
  
  # Show supported formats
  paperlens formats

For more information, visit: https://github.com/gitstq/PaperLens
        """
    )
    
    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"%(prog)s {__version__}"
    )
    
    # Subcommands
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Analyze command
    analyze_parser = subparsers.add_parser(
        "analyze",
        help="Analyze a paper file"
    )
    analyze_parser.add_argument(
        "file",
        help="Paper file to analyze (PDF, TXT, MD, BIB)"
    )
    analyze_parser.add_argument(
        "-f", "--format",
        choices=["markdown", "json", "html", "txt"],
        default="markdown",
        help="Output format (default: markdown)"
    )
    analyze_parser.add_argument(
        "-o", "--output",
        help="Output file path"
    )
    analyze_parser.add_argument(
        "--max-keywords",
        type=int,
        default=15,
        help="Maximum number of keywords to extract (default: 15)"
    )
    analyze_parser.add_argument(
        "--max-summary-sentences",
        type=int,
        default=10,
        help="Maximum sentences in summary (default: 10)"
    )
    analyze_parser.add_argument(
        "--no-quality",
        action="store_true",
        help="Skip quality assessment"
    )
    analyze_parser.add_argument(
        "--no-toc",
        action="store_true",
        help="Skip table of contents in report"
    )
    
    # Quick command
    quick_parser = subparsers.add_parser(
        "quick",
        help="Quick analysis with basic information"
    )
    quick_parser.add_argument(
        "file",
        help="Paper file to analyze"
    )
    
    # Batch command
    batch_parser = subparsers.add_parser(
        "batch",
        help="Batch analyze multiple files"
    )
    batch_parser.add_argument(
        "files",
        nargs="+",
        help="Paper files to analyze"
    )
    batch_parser.add_argument(
        "-o", "--output-dir",
        default="./paperlens_output",
        help="Output directory (default: ./paperlens_output)"
    )
    batch_parser.add_argument(
        "-f", "--format",
        choices=["markdown", "json", "html", "txt"],
        default="markdown",
        help="Output format (default: markdown)"
    )
    
    # Compare command
    compare_parser = subparsers.add_parser(
        "compare",
        help="Compare multiple papers"
    )
    compare_parser.add_argument(
        "files",
        nargs="+",
        help="Paper files to compare"
    )
    
    # Formats command
    subparsers.add_parser(
        "formats",
        help="Show supported file formats"
    )
    
    # Config command
    config_parser = subparsers.add_parser(
        "config",
        help="Manage configuration"
    )
    config_parser.add_argument(
        "--init",
        action="store_true",
        help="Initialize configuration file"
    )
    config_parser.add_argument(
        "--show",
        action="store_true",
        help="Show current configuration"
    )
    config_parser.add_argument(
        "--set",
        nargs=2,
        metavar=("KEY", "VALUE"),
        help="Set configuration value"
    )
    
    return parser


def cmd_analyze(args) -> int:
    """Handle analyze command"""
    # Check file exists
    if not Path(args.file).exists():
        print(f"❌ Error: File not found: {args.file}", file=sys.stderr)
        return 1
    
    # Check format support
    if not ParserFactory.get_parser(args.file):
        print(f"❌ Error: Unsupported file format: {Path(args.file).suffix}", file=sys.stderr)
        return 1
    
    print(f"📄 Analyzing: {args.file}")
    
    # Configure analyzer
    config = PaperLensConfig(
        max_keywords=args.max_keywords,
        max_summary_sentences=args.max_summary_sentences,
        include_quality_score=not args.no_quality,
    )
    
    analyzer = PaperAnalyzer(config)
    result = analyzer.analyze(args.file)
    
    # Generate report
    report_config = ReportConfig(
        format=args.format,
        include_toc=not args.no_toc,
        include_quality=not args.no_quality,
    )
    generator = ReportGenerator(report_config)
    report = generator.generate(result, args.output)
    
    # Output
    if args.output:
        print(f"✅ Report saved to: {args.output}")
    else:
        print()
        print(report)
    
    return 0


def cmd_quick(args) -> int:
    """Handle quick command"""
    if not Path(args.file).exists():
        print(f"❌ Error: File not found: {args.file}", file=sys.stderr)
        return 1
    
    print(f"⚡ Quick analysis: {args.file}")
    print()
    
    analyzer = PaperAnalyzer()
    quick_result = analyzer.quick_analyze(args.file)
    
    print(f"📄 Title: {quick_result.get('title', 'N/A')}")
    print(f"👥 Authors: {', '.join(quick_result.get('authors', [])) or 'N/A'}")
    print(f"🔑 Keywords: {', '.join(quick_result.get('keywords', []))}")
    print(f"📊 Word Count: {quick_result.get('word_count', 0):,}")
    print(f"⭐ Quality Score: {quick_result.get('quality_score', 0):.1f}/100")
    
    if quick_result.get('summary'):
        print(f"\n📝 Summary Preview:")
        print(f"   {quick_result['summary']}")
    
    return 0


def cmd_batch(args) -> int:
    """Handle batch command"""
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"📦 Batch analyzing {len(args.files)} files...")
    print(f"📁 Output directory: {output_dir}")
    print()
    
    config = PaperLensConfig()
    analyzer = PaperAnalyzer(config)
    report_config = ReportConfig(format=args.format)
    generator = ReportGenerator(report_config)
    
    success_count = 0
    for i, file_path in enumerate(args.files, 1):
        if not Path(file_path).exists():
            print(f"[{i}/{len(args.files)}] ❌ Skipped (not found): {file_path}")
            continue
        
        try:
            result = analyzer.analyze(file_path)
            
            # Generate output filename
            title = result.paper.metadata.title or Path(file_path).stem
            safe_title = "".join(c if c.isalnum() or c in " -_" else "_" for c in title)[:50]
            ext = {"markdown": ".md", "json": ".json", "html": ".html", "txt": ".txt"}[args.format]
            output_path = output_dir / f"{safe_title}{ext}"
            
            generator.generate(result, str(output_path))
            print(f"[{i}/{len(args.files)}] ✅ {Path(file_path).name} -> {output_path.name}")
            success_count += 1
            
        except Exception as e:
            print(f"[{i}/{len(args.files)}] ❌ Error processing {file_path}: {e}")
    
    print()
    print(f"✅ Successfully processed: {success_count}/{len(args.files)} files")
    
    return 0


def cmd_compare(args) -> int:
    """Handle compare command"""
    if len(args.files) < 2:
        print("❌ Error: At least 2 files are required for comparison", file=sys.stderr)
        return 1
    
    print(f"🔍 Comparing {len(args.files)} papers...")
    print()
    
    analyzer = PaperAnalyzer()
    comparison = analyzer.compare_papers(args.files)
    
    print("=" * 60)
    print("PAPER COMPARISON")
    print("=" * 60)
    print()
    
    for i, paper in enumerate(comparison["papers"], 1):
        print(f"📄 Paper {i}: {paper['title'] or 'Untitled'}")
        print(f"   Keywords: {', '.join(paper['keywords'][:5])}")
        print(f"   Words: {paper['word_count']:,} | Quality: {paper['quality_score']:.1f}/100")
        print()
    
    if comparison["common_keywords"]:
        print(f"🔑 Common Keywords: {', '.join(comparison['common_keywords'])}")
    else:
        print("🔑 No common keywords found")
    
    return 0


def cmd_formats(args) -> int:
    """Handle formats command"""
    print("📄 Supported File Formats:")
    print()
    
    formats = {
        "PDF": ".pdf - Portable Document Format",
        "Text": ".txt - Plain text files",
        "Markdown": ".md - Markdown documents",
        "BibTeX": ".bib - Bibliography files",
    }
    
    for name, desc in formats.items():
        print(f"  ✅ {desc}")
    
    print()
    print("💡 Tip: For best results with PDFs, ensure the document contains selectable text.")
    
    return 0


def cmd_config(args) -> int:
    """Handle config command"""
    manager = ConfigManager()
    
    if args.init:
        manager.save_config()
        print(f"✅ Configuration file created: {manager.config_path}")
        return 0
    
    if args.show:
        print("📋 Current Configuration:")
        print()
        for key, value in manager.config.to_dict().items():
            print(f"  {key}: {value}")
        return 0
    
    if args.set:
        key, value = args.set
        if hasattr(manager.config, key):
            # Try to convert value to appropriate type
            try:
                current_value = getattr(manager.config, key)
                if isinstance(current_value, bool):
                    value = value.lower() in ("true", "1", "yes")
                elif isinstance(current_value, int):
                    value = int(value)
                elif isinstance(current_value, float):
                    value = float(value)
            except:
                pass
            
            setattr(manager.config, key, value)
            manager.save_config()
            print(f"✅ Set {key} = {value}")
            return 0
        else:
            print(f"❌ Unknown configuration key: {key}")
            return 1
    
    print("Use --init, --show, or --set KEY VALUE")
    return 0


def main() -> int:
    """Main entry point"""
    parser = create_parser()
    args = parser.parse_args()
    
    if args.command is None:
        parser.print_help()
        return 0
    
    # Dispatch to command handler
    handlers = {
        "analyze": cmd_analyze,
        "quick": cmd_quick,
        "batch": cmd_batch,
        "compare": cmd_compare,
        "formats": cmd_formats,
        "config": cmd_config,
    }
    
    handler = handlers.get(args.command)
    if handler:
        return handler(args)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
