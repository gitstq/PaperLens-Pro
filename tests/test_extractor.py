"""Tests for PaperLens extractor module"""

import pytest
from paperlens.extractor import (
    KeywordExtractor,
    CitationExtractor,
    FigureExtractor,
    EntityExtractor,
    SectionExtractor,
    ExtractorFactory,
)


class TestKeywordExtractor:
    """Tests for KeywordExtractor"""
    
    def test_extract_basic(self):
        """Test basic keyword extraction"""
        extractor = KeywordExtractor(max_keywords=10)
        text = """
        Machine learning and deep learning are important fields in artificial intelligence.
        Neural networks are the foundation of deep learning.
        This paper presents a novel approach to natural language processing.
        """
        
        result = extractor.extract(text)
        
        assert len(result.items) <= 10
        assert len(result.items) > 0
        assert result.confidence >= 0
    
    def test_extract_with_stopwords(self):
        """Test that stop words are filtered"""
        extractor = KeywordExtractor(max_keywords=10)
        text = "The and or but in on at to for of with by from as is was"
        
        result = extractor.extract(text)
        
        # Should not contain common stop words
        for word in result.items:
            assert word.lower() not in KeywordExtractor.ENGLISH_STOP_WORDS
    
    def test_extract_chinese(self):
        """Test Chinese keyword extraction"""
        extractor = KeywordExtractor(max_keywords=10)
        text = """
        机器学习和深度学习是人工智能的重要领域。
        神经网络是深度学习的基础。
        本文提出了一种新的自然语言处理方法。
        """
        
        result = extractor.extract(text)
        
        assert len(result.items) > 0
    
    def test_min_length_filter(self):
        """Test minimum length filtering"""
        extractor = KeywordExtractor(min_length=4)
        text = "AI ML NLP are short terms. Machine learning is longer."
        
        result = extractor.extract(text)
        
        # Short terms should be filtered
        for word in result.items:
            assert len(word) >= 4


class TestCitationExtractor:
    """Tests for CitationExtractor"""
    
    def test_extract_apa_style(self):
        """Test APA style citation extraction"""
        extractor = CitationExtractor()
        text = "Previous work (Smith, 2020) showed that... and (Johnson et al., 2021) found..."
        
        result = extractor.extract(text)
        
        assert len(result.items) >= 2
        assert any("Smith" in c.get("author", "") for c in result.items)
    
    def test_extract_ieee_style(self):
        """Test IEEE style citation extraction"""
        extractor = CitationExtractor()
        text = "As shown in [1] and [2-5], the results indicate..."
        
        result = extractor.extract(text)
        
        assert len(result.items) > 0
        assert result.items[0]["type"] == "ieee"
    
    def test_extract_doi(self):
        """Test DOI extraction"""
        extractor = CitationExtractor()
        text = "The paper is available at doi:10.1234/example.2024.001"
        
        result = extractor.extract(text)
        
        assert any(c.get("type") == "doi" for c in result.items)
    
    def test_extract_arxiv(self):
        """Test arXiv citation extraction"""
        extractor = CitationExtractor()
        text = "See arXiv:2401.12345 for more details."
        
        result = extractor.extract(text)
        
        assert any(c.get("type") == "arxiv" for c in result.items)
    
    def test_deduplicate(self):
        """Test citation deduplication"""
        extractor = CitationExtractor(deduplicate=True)
        text = "(Smith, 2020) and (Smith, 2020) are the same."
        
        result = extractor.extract(text)
        
        # Should only have one unique citation
        unique_raw = set(c["raw"] for c in result.items)
        assert len(unique_raw) == len(result.items)


class TestFigureExtractor:
    """Tests for FigureExtractor"""
    
    def test_extract_figures(self):
        """Test figure extraction"""
        extractor = FigureExtractor()
        text = """
        Figure 1: This is the first figure.
        Fig. 2: This is the second figure.
        Figure 3: Another figure with more description.
        """
        
        result = extractor.extract(text)
        
        assert len(result.items) == 3
        assert all(f["type"] == "figure" for f in result.items)
    
    def test_extract_tables(self):
        """Test table extraction"""
        extractor = FigureExtractor()
        text = """
        Table 1: Experimental results.
        Tab. 2: Comparison data.
        """
        
        result = extractor.extract(text)
        
        assert len(result.items) == 2
        assert all(f["type"] == "table" for f in result.items)
    
    def test_extract_chinese_figures(self):
        """Test Chinese figure extraction"""
        extractor = FigureExtractor()
        text = """
        图1: 这是第一个图。
        表1: 这是第一个表。
        """
        
        result = extractor.extract(text)
        
        assert len(result.items) == 2


class TestEntityExtractor:
    """Tests for EntityExtractor"""
    
    def test_extract_email(self):
        """Test email extraction"""
        extractor = EntityExtractor()
        text = "Contact us at author@example.com for more information."
        
        result = extractor.extract(text)
        
        assert any(e["type"] == "email" for e in result.items)
    
    def test_extract_url(self):
        """Test URL extraction"""
        extractor = EntityExtractor()
        text = "Visit https://example.com/paper for details."
        
        result = extractor.extract(text)
        
        assert any(e["type"] == "url" for e in result.items)
    
    def test_extract_doi(self):
        """Test DOI extraction"""
        extractor = EntityExtractor()
        text = "DOI: 10.1234/example.2024.001"
        
        result = extractor.extract(text)
        
        assert any(e["type"] == "doi" for e in result.items)


class TestSectionExtractor:
    """Tests for SectionExtractor"""
    
    def test_extract_numbered_sections(self):
        """Test numbered section extraction"""
        extractor = SectionExtractor()
        text = """
        1. Introduction
        This is the introduction.
        
        2. Methods
        This is the methods section.
        
        2.1. Data Collection
        Details about data.
        """
        
        result = extractor.extract(text)
        
        assert len(result.items) >= 3
    
    def test_extract_named_sections(self):
        """Test named section extraction"""
        extractor = SectionExtractor()
        text = """
        Abstract
        This is the abstract.
        
        Introduction
        This is the introduction.
        
        Conclusion
        This is the conclusion.
        """
        
        result = extractor.extract(text)
        
        assert len(result.items) >= 3


class TestExtractorFactory:
    """Tests for ExtractorFactory"""
    
    def test_get_extractor(self):
        """Test getting extractor by name"""
        extractor = ExtractorFactory.get_extractor("keywords")
        assert isinstance(extractor, KeywordExtractor)
        
        extractor = ExtractorFactory.get_extractor("citations")
        assert isinstance(extractor, CitationExtractor)
    
    def test_available_extractors(self):
        """Test getting available extractors"""
        extractors = ExtractorFactory.available_extractors()
        
        assert "keywords" in extractors
        assert "citations" in extractors
        assert "figures" in extractors
