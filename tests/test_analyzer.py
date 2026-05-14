"""Tests for PaperLens analyzer module"""

import pytest
from paperlens.analyzer import (
    PaperAnalyzer,
    PaperStatistics,
    QualityAssessment,
    AnalysisResult,
)
from paperlens.config import PaperLensConfig


class TestPaperAnalyzer:
    """Tests for PaperAnalyzer"""
    
    def test_analyze_text(self):
        """Test analyzing text content"""
        analyzer = PaperAnalyzer()
        text = """
        Sample Paper Title
        
        Abstract
        This is a sample abstract for testing. It contains important information about the paper.
        
        Keywords: machine learning, testing, analysis
        
        1. Introduction
        This is the introduction section of the paper.
        
        2. Methods
        This is the methods section.
        
        3. Results
        Figure 1: Results visualization.
        Table 1: Experimental data.
        
        4. Conclusion
        This paper presented important findings.
        
        References
        (Smith, 2020) and (Johnson et al., 2021)
        """
        
        result = analyzer.analyze_text(text)
        
        assert result.paper.word_count > 0
        assert len(result.keywords) > 0
        assert result.summary is not None
        assert result.statistics.word_count > 0
    
    def test_quick_analyze(self):
        """Test quick analysis"""
        analyzer = PaperAnalyzer()
        text = """
        Quick Test Paper
        
        Abstract
        This is a quick test abstract.
        
        Keywords: test, quick
        """
        
        result = analyzer.quick_analyze(text)
        
        assert "title" in result
        assert "keywords" in result
        assert "word_count" in result
        assert "quality_score" in result
    
    def test_analyze_with_config(self):
        """Test analysis with custom config"""
        config = PaperLensConfig(
            max_keywords=5,
            max_summary_sentences=3,
            include_quality_score=True,
        )
        analyzer = PaperAnalyzer(config)
        
        text = "Test paper content. " * 100
        result = analyzer.analyze_text(text)
        
        assert len(result.keywords) <= 5
    
    def test_statistics_calculation(self):
        """Test statistics calculation"""
        analyzer = PaperAnalyzer()
        text = """
        Title
        
        Abstract
        Abstract content here.
        
        1. Introduction
        Introduction content.
        
        2. Methods
        Methods content.
        
        Figure 1: A figure.
        Table 1: A table.
        
        (Smith, 2020)
        """
        
        result = analyzer.analyze_text(text)
        
        assert result.statistics.word_count > 0
        assert result.statistics.section_count > 0
        assert result.statistics.figure_count >= 1
        assert result.statistics.table_count >= 1
        assert result.statistics.citation_count >= 1
    
    def test_quality_assessment(self):
        """Test quality assessment"""
        analyzer = PaperAnalyzer()
        
        # Complete paper
        complete_text = """
        Complete Paper Title
        
        Abstract
        This is a complete abstract with sufficient content for testing purposes.
        
        Keywords: complete, paper, testing
        
        1. Introduction
        Introduction section with detailed content.
        
        2. Methods
        Methods section describing the approach.
        
        3. Results
        Results section with findings.
        
        4. Conclusion
        Conclusion summarizing the work.
        
        References
        (Author1, 2020)
        (Author2, 2021)
        (Author3, 2022)
        (Author4, 2023)
        (Author5, 2024)
        """
        
        result = analyzer.analyze_text(complete_text)
        
        assert result.quality.overall_score > 0
        assert result.quality.completeness_score > 0
        assert len(result.quality.issues) >= 0
        assert len(result.quality.recommendations) >= 0


class TestPaperStatistics:
    """Tests for PaperStatistics"""
    
    def test_to_dict(self):
        """Test conversion to dictionary"""
        stats = PaperStatistics(
            word_count=1000,
            char_count=5000,
            sentence_count=50,
            paragraph_count=10,
            page_count=5,
            section_count=4,
            figure_count=3,
            table_count=2,
            citation_count=15,
            equation_count=1,
            readability_score=65.0,
            academic_score=75.0,
            structure_score=80.0,
        )
        
        d = stats.to_dict()
        
        assert d["word_count"] == 1000
        assert d["figure_count"] == 3
        assert d["readability_score"] == 65.0


class TestQualityAssessment:
    """Tests for QualityAssessment"""
    
    def test_to_dict(self):
        """Test conversion to dictionary"""
        quality = QualityAssessment(
            overall_score=75.0,
            completeness_score=80.0,
            clarity_score=70.0,
            citation_quality=65.0,
            structure_quality=85.0,
            issues=["Missing keywords"],
            recommendations=["Add more citations"],
        )
        
        d = quality.to_dict()
        
        assert d["overall_score"] == 75.0
        assert len(d["issues"]) == 1
        assert len(d["recommendations"]) == 1


class TestAnalysisResult:
    """Tests for AnalysisResult"""
    
    def test_to_dict(self):
        """Test conversion to dictionary"""
        result = AnalysisResult(
            keywords=["test", "analysis"],
            statistics=PaperStatistics(word_count=100),
            quality=QualityAssessment(overall_score=75.0),
            source_file="test.txt",
            analysis_time=0.5,
        )
        
        d = result.to_dict()
        
        assert d["keywords"] == ["test", "analysis"]
        assert d["statistics"]["word_count"] == 100
        assert d["quality"]["overall_score"] == 75.0
        assert d["source_file"] == "test.txt"
        assert d["analysis_time"] == 0.5
