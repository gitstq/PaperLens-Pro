"""
PaperLens Parser Module
文献解析模块 - 支持PDF、BibTeX、纯文本格式
"""

import re
import os
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Any
from pathlib import Path
import xml.etree.ElementTree as ET


@dataclass
class PaperMetadata:
    """Paper metadata container"""
    title: str = ""
    authors: List[str] = field(default_factory=list)
    abstract: str = ""
    keywords: List[str] = field(default_factory=list)
    doi: Optional[str] = None
    arxiv_id: Optional[str] = None
    pubmed_id: Optional[str] = None
    journal: Optional[str] = None
    year: Optional[int] = None
    volume: Optional[str] = None
    issue: Optional[str] = None
    pages: Optional[str] = None
    publisher: Optional[str] = None
    language: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "title": self.title,
            "authors": self.authors,
            "abstract": self.abstract,
            "keywords": self.keywords,
            "doi": self.doi,
            "arxiv_id": self.arxiv_id,
            "pubmed_id": self.pubmed_id,
            "journal": self.journal,
            "year": self.year,
            "volume": self.volume,
            "issue": self.issue,
            "pages": self.pages,
            "publisher": self.publisher,
            "language": self.language,
        }


@dataclass
class Section:
    """Paper section container"""
    title: str
    content: str
    level: int = 1
    subsections: List["Section"] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "title": self.title,
            "content": self.content,
            "level": self.level,
            "subsections": [s.to_dict() for s in self.subsections],
        }


@dataclass
class Figure:
    """Paper figure container"""
    caption: str
    figure_id: str
    page: Optional[int] = None
    figure_type: str = "figure"  # figure, table, equation
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "caption": self.caption,
            "figure_id": self.figure_id,
            "page": self.page,
            "figure_type": self.figure_type,
        }


@dataclass
class Citation:
    """Paper citation container"""
    raw_text: str
    authors: List[str] = field(default_factory=list)
    year: Optional[int] = None
    title: Optional[str] = None
    journal: Optional[str] = None
    doi: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "raw_text": self.raw_text,
            "authors": self.authors,
            "year": self.year,
            "title": self.title,
            "journal": self.journal,
            "doi": self.doi,
        }


@dataclass
class ParsedPaper:
    """Complete parsed paper container"""
    metadata: PaperMetadata = field(default_factory=PaperMetadata)
    sections: List[Section] = field(default_factory=list)
    figures: List[Figure] = field(default_factory=list)
    citations: List[Citation] = field(default_factory=list)
    full_text: str = ""
    page_count: int = 0
    word_count: int = 0
    char_count: int = 0
    source_file: str = ""
    parse_errors: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "metadata": self.metadata.to_dict(),
            "sections": [s.to_dict() for s in self.sections],
            "figures": [f.to_dict() for f in self.figures],
            "citations": [c.to_dict() for c in self.citations],
            "full_text": self.full_text,
            "page_count": self.page_count,
            "word_count": self.word_count,
            "char_count": self.char_count,
            "source_file": self.source_file,
            "parse_errors": self.parse_errors,
        }


class BaseParser(ABC):
    """Abstract base parser"""
    
    @abstractmethod
    def parse(self, content: Any) -> ParsedPaper:
        """Parse content and return ParsedPaper"""
        pass
    
    @abstractmethod
    def supports_format(self, file_path: str) -> bool:
        """Check if parser supports the file format"""
        pass


class TextParser(BaseParser):
    """Plain text parser"""
    
    # Section header patterns
    SECTION_PATTERNS = [
        r"^#+\s*(.+)$",  # Markdown headers
        r"^(\d+(?:\.\d+)*)\s+[A-Z][^.]+$",  # Numbered sections
        r"^(Abstract|Introduction|Methods?|Results?|Discussion|Conclusion|References|Acknowledgements?)\s*$",
        r"^(摘要|引言|方法|结果|讨论|结论|参考文献|致谢)\s*$",
    ]
    
    # Figure/Table patterns
    FIGURE_PATTERNS = [
        r"(Figure|Fig\.?)\s*(\d+)[:\.]?\s*(.+)",
        r"(Table|Tab\.?)\s*(\d+)[:\.]?\s*(.+)",
        r"(图|表)\s*(\d+)[:\.]?\s*(.+)",
    ]
    
    # Citation patterns
    CITATION_PATTERNS = [
        r"\(([^)]+,\s*\d{4}[a-z]?)\)",  # (Author, Year)
        r"\[([^\]]+\d{4}[^\]]*)\]",  # [Author Year]
        r"\[(\d+)\]",  # [1]
        r"（([^）]+，\s*\d{4}[a-z]?)）",  # Chinese citations
    ]
    
    def parse(self, content: str) -> ParsedPaper:
        """Parse plain text content"""
        paper = ParsedPaper()
        paper.full_text = content
        paper.char_count = len(content)
        paper.word_count = len(content.split())
        
        # Extract metadata
        self._extract_metadata(content, paper)
        
        # Extract sections
        self._extract_sections(content, paper)
        
        # Extract figures
        self._extract_figures(content, paper)
        
        # Extract citations
        self._extract_citations(content, paper)
        
        return paper
    
    def supports_format(self, file_path: str) -> bool:
        ext = Path(file_path).suffix.lower()
        return ext in [".txt", ".md", ".text"]
    
    def _extract_metadata(self, content: str, paper: ParsedPaper) -> None:
        """Extract metadata from text"""
        lines = content.split("\n")
        
        # First non-empty line is often the title
        for line in lines[:10]:
            line = line.strip()
            if line and len(line) > 10 and len(line) < 300:
                paper.metadata.title = line
                break
        
        # Extract abstract
        abstract_match = re.search(
            r"(?:Abstract|摘要)[\s:\n]*(.+?)(?=\n\n|\n(?:Introduction|引言|Keywords|关键词|1\.))",
            content, re.DOTALL | re.IGNORECASE
        )
        if abstract_match:
            paper.metadata.abstract = abstract_match.group(1).strip()
        
        # Extract keywords
        keywords_match = re.search(
            r"(?:Keywords?|关键词)[\s:：]*([^\n]+)",
            content, re.IGNORECASE
        )
        if keywords_match:
            keywords = re.split(r"[;,，；]", keywords_match.group(1))
            paper.metadata.keywords = [k.strip() for k in keywords if k.strip()]
        
        # Extract DOI
        doi_match = re.search(r"10\.\d{4,}/[^\s]+", content)
        if doi_match:
            paper.metadata.doi = doi_match.group(0)
        
        # Extract arXiv ID
        arxiv_match = re.search(r"arXiv[:\s]*(\d{4}\.\d{4,5})", content)
        if arxiv_match:
            paper.metadata.arxiv_id = arxiv_match.group(1)
    
    def _extract_sections(self, content: str, paper: ParsedPaper) -> None:
        """Extract sections from text"""
        lines = content.split("\n")
        current_section = None
        current_content = []
        
        for line in lines:
            is_header = False
            header_text = None
            header_level = 1
            
            # Check for markdown headers
            md_match = re.match(r"^(#{1,6})\s+(.+)$", line)
            if md_match:
                is_header = True
                header_level = len(md_match.group(1))
                header_text = md_match.group(2).strip()
            
            # Check for numbered sections
            if not is_header:
                num_match = re.match(r"^(\d+(?:\.\d+)*)\s+([A-Z\u4e00-\u9fff][^.]+)$", line)
                if num_match:
                    is_header = True
                    header_level = num_match.group(1).count(".") + 1
                    header_text = num_match.group(2).strip()
            
            # Check for common section names
            if not is_header:
                for pattern in self.SECTION_PATTERNS[2:]:
                    if re.match(pattern, line.strip(), re.IGNORECASE):
                        is_header = True
                        header_text = line.strip()
                        break
            
            if is_header and header_text:
                # Save previous section
                if current_section:
                    current_section.content = "\n".join(current_content).strip()
                    paper.sections.append(current_section)
                
                # Start new section
                current_section = Section(
                    title=header_text,
                    content="",
                    level=header_level
                )
                current_content = []
            elif current_section:
                current_content.append(line)
        
        # Save last section
        if current_section:
            current_section.content = "\n".join(current_content).strip()
            paper.sections.append(current_section)
    
    def _extract_figures(self, content: str, paper: ParsedPaper) -> None:
        """Extract figures and tables"""
        for pattern in self.FIGURE_PATTERNS:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                fig_type = "figure" if "fig" in match.group(1).lower() or "图" in match.group(1) else "table"
                figure = Figure(
                    caption=match.group(3).strip() if len(match.groups()) >= 3 else "",
                    figure_id=f"{fig_type[0].upper()}{match.group(2)}",
                    figure_type=fig_type
                )
                paper.figures.append(figure)
    
    def _extract_citations(self, content: str, paper: ParsedPaper) -> None:
        """Extract citations"""
        seen = set()
        for pattern in self.CITATION_PATTERNS:
            matches = re.finditer(pattern, content)
            for match in matches:
                raw = match.group(1).strip()
                if raw not in seen:
                    seen.add(raw)
                    citation = Citation(raw_text=raw)
                    
                    # Try to parse author and year
                    author_year = re.search(r"([^,，]+)[,，]\s*(\d{4})", raw)
                    if author_year:
                        citation.authors = [author_year.group(1).strip()]
                        citation.year = int(author_year.group(2))
                    
                    paper.citations.append(citation)


class BibTeXParser(BaseParser):
    """BibTeX parser"""
    
    ENTRY_TYPES = ["article", "book", "inproceedings", "conference", "phdthesis", 
                   "mastersthesis", "techreport", "misc", "online"]
    
    def parse(self, content: str) -> ParsedPaper:
        """Parse BibTeX content"""
        paper = ParsedPaper()
        
        # Parse BibTeX entries
        entries = self._parse_bibtex_entries(content)
        
        if entries:
            # Use first entry as main paper
            first_entry = entries[0]
            paper.metadata = self._entry_to_metadata(first_entry)
            
            # Store all entries as citations
            for entry in entries[1:]:
                citation = Citation(
                    raw_text=entry.get("raw", ""),
                    authors=self._parse_authors(entry.get("author", "")),
                    year=self._parse_year(entry.get("year")),
                    title=entry.get("title", ""),
                    journal=entry.get("journal", entry.get("booktitle", "")),
                    doi=entry.get("doi"),
                )
                paper.citations.append(citation)
        
        paper.full_text = content
        paper.char_count = len(content)
        paper.word_count = len(content.split())
        
        return paper
    
    def supports_format(self, file_path: str) -> bool:
        ext = Path(file_path).suffix.lower()
        return ext in [".bib", ".bibtex"]
    
    def _parse_bibtex_entries(self, content: str) -> List[Dict[str, str]]:
        """Parse all BibTeX entries"""
        entries = []
        entry_pattern = r"@(\w+)\s*\{([^,]+),\s*((?:[^{}]*\{[^{}]*\})*[^{}]*)\}"
        
        for match in re.finditer(entry_pattern, content, re.DOTALL):
            entry_type = match.group(1).lower()
            if entry_type in self.ENTRY_TYPES or entry_type == "string":
                entry = {
                    "type": entry_type,
                    "key": match.group(2).strip(),
                    "raw": match.group(0),
                }
                
                # Parse fields
                fields = match.group(3)
                field_pattern = r'(\w+)\s*=\s*[{\"]([^}\"]*)[}\"]'
                for field_match in re.finditer(field_pattern, fields):
                    entry[field_match.group(1).lower()] = field_match.group(2).strip()
                
                entries.append(entry)
        
        return entries
    
    def _entry_to_metadata(self, entry: Dict[str, str]) -> PaperMetadata:
        """Convert BibTeX entry to PaperMetadata"""
        return PaperMetadata(
            title=entry.get("title", ""),
            authors=self._parse_authors(entry.get("author", "")),
            abstract=entry.get("abstract", ""),
            keywords=self._parse_keywords(entry.get("keywords", "")),
            doi=entry.get("doi"),
            journal=entry.get("journal", entry.get("booktitle", "")),
            year=self._parse_year(entry.get("year")),
            volume=entry.get("volume"),
            issue=entry.get("number"),
            pages=entry.get("pages"),
            publisher=entry.get("publisher"),
        )
    
    def _parse_authors(self, author_str: str) -> List[str]:
        """Parse author string"""
        if not author_str:
            return []
        
        # Handle "and" separator
        authors = re.split(r"\s+and\s+", author_str)
        result = []
        
        for author in authors:
            # Handle "Last, First" format
            if "," in author:
                parts = author.split(",", 1)
                if len(parts) == 2:
                    result.append(f"{parts[1].strip()} {parts[0].strip()}")
                else:
                    result.append(author.strip())
            else:
                result.append(author.strip())
        
        return result
    
    def _parse_year(self, year_str: str) -> Optional[int]:
        """Parse year string"""
        if not year_str:
            return None
        match = re.search(r"(\d{4})", year_str)
        return int(match.group(1)) if match else None
    
    def _parse_keywords(self, keywords_str: str) -> List[str]:
        """Parse keywords string"""
        if not keywords_str:
            return []
        return [k.strip() for k in re.split(r"[;,]", keywords_str) if k.strip()]


class PDFParser(BaseParser):
    """PDF parser - lightweight implementation without external dependencies"""
    
    # PDF structure markers
    PDF_HEADER = b"%PDF-"
    PDF_FOOTER = b"%%EOF"
    
    # Text extraction patterns
    STREAM_PATTERN = rb"stream\r?\n(.*?)\r?\nendstream"
    TEXT_PATTERN = rb"T[jJ]|\((.*?)\)"
    
    def parse(self, content: bytes) -> ParsedPaper:
        """Parse PDF content (bytes)"""
        paper = ParsedPaper()
        paper.source_file = "pdf_bytes"
        
        try:
            # Basic PDF structure validation
            if not content.startswith(self.PDF_HEADER):
                paper.parse_errors.append("Invalid PDF header")
                return paper
            
            # Extract text from PDF
            text = self._extract_text(content)
            paper.full_text = text
            paper.char_count = len(text)
            paper.word_count = len(text.split())
            paper.page_count = self._count_pages(content)
            
            # Use text parser for further extraction
            text_parser = TextParser()
            text_paper = text_parser.parse(text)
            
            # Copy extracted data
            paper.metadata = text_paper.metadata
            paper.sections = text_paper.sections
            paper.figures = text_paper.figures
            paper.citations = text_paper.citations
            
        except Exception as e:
            paper.parse_errors.append(f"PDF parsing error: {str(e)}")
        
        return paper
    
    def parse_file(self, file_path: str) -> ParsedPaper:
        """Parse PDF file"""
        with open(file_path, "rb") as f:
            content = f.read()
        paper = self.parse(content)
        paper.source_file = file_path
        return paper
    
    def supports_format(self, file_path: str) -> bool:
        ext = Path(file_path).suffix.lower()
        return ext == ".pdf"
    
    def _extract_text(self, content: bytes) -> str:
        """Extract text from PDF content"""
        text_parts = []
        
        # Find all stream objects
        for match in re.finditer(self.STREAM_PATTERN, content, re.DOTALL):
            stream_data = match.group(1)
            
            # Try to decompress if needed (basic check for FlateDecode)
            try:
                # Check if stream is compressed
                if b"FlateDecode" in content[max(0, match.start()-200):match.start()]:
                    import zlib
                    try:
                        stream_data = zlib.decompress(stream_data)
                    except:
                        pass
            except:
                pass
            
            # Extract text operators
            try:
                # Look for text showing operators
                text_matches = re.findall(rb"\(([^)]+)\)", stream_data)
                for tm in text_matches:
                    try:
                        decoded = tm.decode("utf-8", errors="ignore")
                        if decoded.strip():
                            text_parts.append(decoded)
                    except:
                        pass
            except:
                pass
        
        return " ".join(text_parts)
    
    def _count_pages(self, content: bytes) -> int:
        """Count PDF pages"""
        # Count /Type /Page objects (excluding /Pages)
        page_pattern = rb"/Type\s*/Page[^s]"
        matches = re.findall(page_pattern, content)
        return len(matches)


class ParserFactory:
    """Factory for creating appropriate parser"""
    
    _parsers = {
        ".txt": TextParser,
        ".md": TextParser,
        ".text": TextParser,
        ".bib": BibTeXParser,
        ".bibtex": BibTeXParser,
        ".pdf": PDFParser,
    }
    
    @classmethod
    def get_parser(cls, file_path: str) -> Optional[BaseParser]:
        """Get appropriate parser for file"""
        ext = Path(file_path).suffix.lower()
        parser_class = cls._parsers.get(ext)
        return parser_class() if parser_class else None
    
    @classmethod
    def register_parser(cls, extension: str, parser_class: type) -> None:
        """Register custom parser"""
        cls._parsers[extension.lower()] = parser_class
    
    @classmethod
    def supported_formats(cls) -> List[str]:
        """Get list of supported formats"""
        return list(cls._parsers.keys())


def parse_file(file_path: str) -> ParsedPaper:
    """Convenience function to parse a file"""
    parser = ParserFactory.get_parser(file_path)
    if not parser:
        raise ValueError(f"Unsupported file format: {file_path}")
    
    if isinstance(parser, PDFParser):
        return parser.parse_file(file_path)
    else:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        paper = parser.parse(content)
        paper.source_file = file_path
        return paper
