"""Tests for PaperLens parser module"""

import pytest
from paperlens.parser import (
    TextParser,
    BibTeXParser,
    ParsedPaper,
    PaperMetadata,
    Section,
    Figure,
    Citation,
    ParserFactory,
    parse_file,
)


class TestTextParser:
    """Tests for TextParser"""
    
    def test_supports_format(self):
        """Test format support detection"""
        parser = TextParser()
        assert parser.supports_format("test.txt")
        assert parser.supports_format("test.md")
        assert parser.supports_format("test.text")
        assert not parser.supports_format("test.pdf")
    
    def test_parse_basic_text(self):
        """Test basic text parsing"""
        parser = TextParser()
        text = """
        This is a sample paper title
        
        Abstract
        This is the abstract of the paper. It contains important information.
        
        Keywords: machine learning, deep learning, neural networks
        
        1. Introduction
        This is the introduction section.
        
        2. Methods
        This is the methods section.
        
        3. Results
        Figure 1: This is a sample figure.
        Table 1: This is a sample table.
        
        4. Conclusion
        This is the conclusion.
        
        References
        (Smith, 2020) and (Johnson et al., 2021)
        """
        
        paper = parser.parse(text)
        
        assert paper.word_count > 0
        assert paper.char_count > 0
        assert len(paper.metadata.keywords) > 0
        assert "machine learning" in paper.metadata.keywords
        assert len(paper.sections) > 0
        assert len(paper.figures) > 0
        assert len(paper.citations) > 0
    
    def test_extract_title(self):
        """Test title extraction"""
        parser = TextParser()
        text = "Sample Paper Title\n\nThis is the rest of the paper."
        
        paper = parser.parse(text)
        assert "Sample Paper Title" in paper.metadata.title
    
    def test_extract_abstract(self):
        """Test abstract extraction"""
        parser = TextParser()
        text = """
        Title
        
        Abstract
        This is the abstract content that should be extracted.
        
        Introduction
        The rest of the paper.
        """
        
        paper = parser.parse(text)
        assert "abstract content" in paper.metadata.abstract.lower()
    
    def test_extract_doi(self):
        """Test DOI extraction"""
        parser = TextParser()
        text = "Paper with DOI: 10.1234/example.2024.001"
        
        paper = parser.parse(text)
        assert paper.metadata.doi == "10.1234/example.2024.001"
    
    def test_extract_arxiv(self):
        """Test arXiv ID extraction"""
        parser = TextParser()
        text = "Paper from arXiv:2401.12345"
        
        paper = parser.parse(text)
        assert paper.metadata.arxiv_id == "2401.12345"


class TestBibTeXParser:
    """Tests for BibTeXParser"""
    
    def test_supports_format(self):
        """Test format support detection"""
        parser = BibTeXParser()
        assert parser.supports_format("test.bib")
        assert parser.supports_format("test.bibtex")
        assert not parser.supports_format("test.txt")
    
    def test_parse_basic_bibtex(self):
        """Test basic BibTeX parsing"""
        parser = BibTeXParser()
        bibtex = """
        @article{smith2024,
            author = {John Smith and Jane Doe},
            title = {A Sample Paper on Machine Learning},
            journal = {Journal of AI Research},
            year = {2024},
            volume = {10},
            pages = {1-20},
            doi = {10.1234/sample.2024.001},
            abstract = {This is the abstract.},
            keywords = {machine learning, AI}
        }
        """
        
        paper = parser.parse(bibtex)
        
        assert "Sample Paper" in paper.metadata.title
        assert len(paper.metadata.authors) == 2
        assert paper.metadata.year == 2024
        assert paper.metadata.doi == "10.1234/sample.2024.001"
    
    def test_parse_multiple_entries(self):
        """Test parsing multiple BibTeX entries"""
        parser = BibTeXParser()
        bibtex = """
        @article{main2024,
            author = {Main Author},
            title = {Main Paper},
            year = {2024}
        }
        
        @article{ref2023,
            author = {Reference Author},
            title = {Referenced Paper},
            year = {2023}
        }
        """
        
        paper = parser.parse(bibtex)
        assert len(paper.citations) == 1  # Second entry becomes citation


class TestParserFactory:
    """Tests for ParserFactory"""
    
    def test_get_parser_txt(self):
        """Test getting parser for txt files"""
        parser = ParserFactory.get_parser("test.txt")
        assert isinstance(parser, TextParser)
    
    def test_get_parser_bib(self):
        """Test getting parser for bib files"""
        parser = ParserFactory.get_parser("test.bib")
        assert isinstance(parser, BibTeXParser)
    
    def test_get_parser_unsupported(self):
        """Test getting parser for unsupported files"""
        parser = ParserFactory.get_parser("test.xyz")
        assert parser is None
    
    def test_supported_formats(self):
        """Test getting supported formats list"""
        formats = ParserFactory.supported_formats()
        assert ".txt" in formats
        assert ".bib" in formats
        assert ".pdf" in formats


class TestParsedPaper:
    """Tests for ParsedPaper dataclass"""
    
    def test_to_dict(self):
        """Test conversion to dictionary"""
        paper = ParsedPaper(
            metadata=PaperMetadata(title="Test Paper"),
            sections=[Section(title="Intro", content="Content")],
            figures=[Figure(caption="Fig 1", figure_id="F1")],
            citations=[Citation(raw_text="(Smith, 2020)")],
            full_text="Test content",
            word_count=2,
        )
        
        d = paper.to_dict()
        
        assert d["metadata"]["title"] == "Test Paper"
        assert len(d["sections"]) == 1
        assert len(d["figures"]) == 1
        assert len(d["citations"]) == 1
        assert d["word_count"] == 2
