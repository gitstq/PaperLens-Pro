"""
PaperLens - Lightweight Scientific Literature Intelligent Analysis Engine
轻量级科研文献智能分析引擎

A zero-dependency CLI tool for analyzing, summarizing, and extracting insights
from scientific papers in PDF, BibTeX, and plain text formats.
"""

__version__ = "1.0.0"
__author__ = "gitstq"
__description__ = "Lightweight Scientific Literature Intelligent Analysis Engine"

from .analyzer import PaperAnalyzer
from .parser import PDFParser, BibTeXParser, TextParser
from .extractor import KeywordExtractor, CitationExtractor, FigureExtractor
from .summarizer import PaperSummarizer
from .report import ReportGenerator

__all__ = [
    "PaperAnalyzer",
    "PDFParser",
    "BibTeXParser", 
    "TextParser",
    "KeywordExtractor",
    "CitationExtractor",
    "FigureExtractor",
    "PaperSummarizer",
    "ReportGenerator",
]
