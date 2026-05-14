"""
PaperLens Analyzer Module
论文分析主模块
"""

import re
import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from pathlib import Path

from .parser import (
    ParsedPaper, PaperMetadata, Section, Figure, Citation,
    parse_file, ParserFactory, TextParser
)
from .extractor import (
    KeywordExtractor, CitationExtractor, FigureExtractor,
    EntityExtractor, SectionExtractor, ExtractionResult
)
from .summarizer import PaperSummarizer, SummaryResult
from .config import PaperLensConfig, get_config


@dataclass
class PaperStatistics:
    """Paper statistics container"""
    word_count: int = 0
    char_count: int = 0
    sentence_count: int = 0
    paragraph_count: int = 0
    page_count: int = 0
    
    # Content statistics
    section_count: int = 0
    figure_count: int = 0
    table_count: int = 0
    citation_count: int = 0
    equation_count: int = 0
    
    # Quality metrics
    readability_score: float = 0.0
    academic_score: float = 0.0
    structure_score: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "word_count": self.word_count,
            "char_count": self.char_count,
            "sentence_count": self.sentence_count,
            "paragraph_count": self.paragraph_count,
            "page_count": self.page_count,
            "section_count": self.section_count,
            "figure_count": self.figure_count,
            "table_count": self.table_count,
            "citation_count": self.citation_count,
            "equation_count": self.equation_count,
            "readability_score": round(self.readability_score, 2),
            "academic_score": round(self.academic_score, 2),
            "structure_score": round(self.structure_score, 2),
        }


@dataclass
class QualityAssessment:
    """Paper quality assessment"""
    overall_score: float = 0.0
    completeness_score: float = 0.0
    clarity_score: float = 0.0
    citation_quality: float = 0.0
    structure_quality: float = 0.0
    issues: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "overall_score": round(self.overall_score, 2),
            "completeness_score": round(self.completeness_score, 2),
            "clarity_score": round(self.clarity_score, 2),
            "citation_quality": round(self.citation_quality, 2),
            "structure_quality": round(self.structure_quality, 2),
            "issues": self.issues,
            "recommendations": self.recommendations,
        }


@dataclass
class AnalysisResult:
    """Complete analysis result"""
    # Parsed content
    paper: ParsedPaper = field(default_factory=ParsedPaper)
    
    # Extracted information
    keywords: List[str] = field(default_factory=list)
    summary: Optional[SummaryResult] = None
    
    # Statistics
    statistics: PaperStatistics = field(default_factory=PaperStatistics)
    
    # Quality assessment
    quality: QualityAssessment = field(default_factory=QualityAssessment)
    
    # Metadata
    source_file: str = ""
    analysis_time: float = 0.0
    config_used: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "paper": self.paper.to_dict(),
            "keywords": self.keywords,
            "summary": self.summary.to_dict() if self.summary else None,
            "statistics": self.statistics.to_dict(),
            "quality": self.quality.to_dict(),
            "source_file": self.source_file,
            "analysis_time": round(self.analysis_time, 3),
            "config_used": self.config_used,
        }


class PaperAnalyzer:
    """
    Main paper analyzer class
    论文分析主类
    """
    
    # Required sections for academic papers
    REQUIRED_SECTIONS_EN = [
        "abstract", "introduction", "method", "result", "conclusion"
    ]
    REQUIRED_SECTIONS_ZH = [
        "摘要", "引言", "方法", "结果", "结论"
    ]
    
    def __init__(self, config: Optional[PaperLensConfig] = None):
        self.config = config or get_config()
        
        # Initialize extractors
        self.keyword_extractor = KeywordExtractor(
            max_keywords=self.config.max_keywords,
            min_length=self.config.min_keyword_length,
        )
        self.citation_extractor = CitationExtractor()
        self.figure_extractor = FigureExtractor()
        self.entity_extractor = EntityExtractor()
        self.section_extractor = SectionExtractor()
        
        # Initialize summarizer
        self.summarizer = PaperSummarizer(
            max_summary_sentences=self.config.max_summary_sentences,
            llm_backend=self.config.llm_backend,
        )
    
    def analyze(self, source: str) -> AnalysisResult:
        """
        Analyze paper from file path or text content
        
        Args:
            source: File path or text content
        
        Returns:
            AnalysisResult with complete analysis
        """
        import time
        start_time = time.time()
        
        result = AnalysisResult()
        result.config_used = self.config.to_dict()
        
        try:
            # Parse paper
            if Path(source).exists():
                result.paper = parse_file(source)
                result.source_file = source
            else:
                # Treat as text content
                parser = TextParser()
                result.paper = parser.parse(source)
                result.source_file = "text_input"
            
            # Extract keywords
            if result.paper.full_text:
                kw_result = self.keyword_extractor.extract(result.paper.full_text)
                result.keywords = kw_result.items
            
            # Generate summary
            if result.paper.abstract:
                # Use abstract for summary if available
                result.summary = SummaryResult(
                    summary=result.paper.abstract,
                    key_points=[result.paper.abstract[:200]],
                    word_count=len(result.paper.abstract.split()),
                    method="original_abstract",
                )
            elif result.paper.full_text:
                result.summary = self.summarizer.summarize(result.paper.full_text)
            
            # Calculate statistics
            result.statistics = self._calculate_statistics(result.paper)
            
            # Assess quality
            if self.config.include_quality_score:
                result.quality = self._assess_quality(result.paper, result.statistics)
            
        except Exception as e:
            result.paper.parse_errors.append(f"Analysis error: {str(e)}")
        
        result.analysis_time = time.time() - start_time
        return result
    
    def analyze_file(self, file_path: str) -> AnalysisResult:
        """Analyze paper from file"""
        return self.analyze(file_path)
    
    def analyze_text(self, text: str) -> AnalysisResult:
        """Analyze paper from text content"""
        return self.analyze(text)
    
    def _calculate_statistics(self, paper: ParsedPaper) -> PaperStatistics:
        """Calculate paper statistics"""
        stats = PaperStatistics()
        
        # Basic counts
        stats.word_count = paper.word_count
        stats.char_count = paper.char_count
        stats.page_count = paper.page_count
        
        # Sentence count
        if paper.full_text:
            stats.sentence_count = len(re.split(r"[.!?。！？]", paper.full_text))
            stats.paragraph_count = len([p for p in paper.full_text.split("\n\n") if p.strip()])
        
        # Content counts
        stats.section_count = len(paper.sections)
        stats.figure_count = len([f for f in paper.figures if f.figure_type == "figure"])
        stats.table_count = len([f for f in paper.figures if f.figure_type == "table"])
        stats.citation_count = len(paper.citations)
        stats.equation_count = len([f for f in paper.figures if f.figure_type == "equation"])
        
        # Readability score (simplified Flesch-like)
        if paper.full_text:
            stats.readability_score = self._calculate_readability(paper.full_text)
        
        # Academic score
        stats.academic_score = self._calculate_academic_score(paper)
        
        # Structure score
        stats.structure_score = self._calculate_structure_score(paper)
        
        return stats
    
    def _calculate_readability(self, text: str) -> float:
        """Calculate readability score (0-100)"""
        words = text.split()
        if not words:
            return 0.0
        
        # Average word length
        avg_word_length = sum(len(w) for w in words) / len(words)
        
        # Average sentence length
        sentences = re.split(r"[.!?。！？]", text)
        sentences = [s.strip() for s in sentences if s.strip()]
        avg_sentence_length = len(words) / len(sentences) if sentences else 0
        
        # Simplified score (lower is more readable for academic papers)
        # Academic papers tend to have longer words and sentences
        score = 100 - (avg_word_length * 5) - (avg_sentence_length * 0.5)
        
        return max(0, min(100, score))
    
    def _calculate_academic_score(self, paper: ParsedPaper) -> float:
        """Calculate academic paper quality score (0-100)"""
        score = 0.0
        
        # Has abstract
        if paper.metadata.abstract:
            score += 15
        
        # Has keywords
        if paper.metadata.keywords:
            score += 10
        
        # Has DOI
        if paper.metadata.doi:
            score += 10
        
        # Has multiple authors
        if len(paper.metadata.authors) >= 2:
            score += 10
        
        # Has citations
        if len(paper.citations) >= 10:
            score += 15
        elif len(paper.citations) >= 5:
            score += 10
        elif len(paper.citations) >= 1:
            score += 5
        
        # Has figures/tables
        if len(paper.figures) >= 3:
            score += 10
        elif len(paper.figures) >= 1:
            score += 5
        
        # Has sections
        if len(paper.sections) >= 5:
            score += 15
        elif len(paper.sections) >= 3:
            score += 10
        
        # Word count
        if paper.word_count >= 3000:
            score += 15
        elif paper.word_count >= 1500:
            score += 10
        
        return min(100, score)
    
    def _calculate_structure_score(self, paper: ParsedPaper) -> float:
        """Calculate paper structure score (0-100)"""
        if not paper.sections:
            return 0.0
        
        section_titles = [s.title.lower() for s in paper.sections]
        score = 0.0
        
        # Check for required sections
        for required in self.REQUIRED_SECTIONS_EN:
            for title in section_titles:
                if required in title:
                    score += 15
                    break
        
        for required in self.REQUIRED_SECTIONS_ZH:
            for title in section_titles:
                if required in title:
                    score += 15
                    break
        
        # Check section hierarchy
        has_hierarchy = any(s.level > 1 for s in paper.sections)
        if has_hierarchy:
            score += 10
        
        return min(100, score)
    
    def _assess_quality(self, paper: ParsedPaper, stats: PaperStatistics) -> QualityAssessment:
        """Assess paper quality"""
        assessment = QualityAssessment()
        
        # Completeness score
        completeness = 0.0
        if paper.metadata.title:
            completeness += 20
        if paper.metadata.abstract:
            completeness += 25
        if paper.metadata.authors:
            completeness += 15
        if paper.metadata.keywords:
            completeness += 10
        if paper.metadata.doi:
            completeness += 10
        if paper.sections:
            completeness += 20
        assessment.completeness_score = completeness
        
        # Clarity score
        assessment.clarity_score = stats.readability_score
        
        # Citation quality
        if stats.citation_count >= 20:
            assessment.citation_quality = 90
        elif stats.citation_count >= 10:
            assessment.citation_quality = 70
        elif stats.citation_count >= 5:
            assessment.citation_quality = 50
        else:
            assessment.citation_quality = stats.citation_count * 10
        
        # Structure quality
        assessment.structure_quality = stats.structure_score
        
        # Overall score
        assessment.overall_score = (
            assessment.completeness_score * 0.3 +
            assessment.clarity_score * 0.2 +
            assessment.citation_quality * 0.25 +
            assessment.structure_quality * 0.25
        )
        
        # Identify issues
        if not paper.metadata.abstract:
            assessment.issues.append("Missing abstract")
        if not paper.metadata.keywords:
            assessment.issues.append("Missing keywords")
        if stats.citation_count < 5:
            assessment.issues.append("Low citation count")
        if not paper.sections:
            assessment.issues.append("No clear section structure")
        
        # Generate recommendations
        if assessment.completeness_score < 70:
            assessment.recommendations.append("Add missing metadata (abstract, keywords, DOI)")
        if assessment.citation_quality < 50:
            assessment.recommendations.append("Add more citations to support claims")
        if assessment.structure_quality < 50:
            assessment.recommendations.append("Improve paper structure with clear sections")
        
        return assessment
    
    def quick_analyze(self, source: str) -> Dict[str, Any]:
        """Quick analysis for basic information"""
        result = self.analyze(source)
        
        return {
            "title": result.paper.metadata.title,
            "authors": result.paper.metadata.authors,
            "keywords": result.keywords[:10],
            "word_count": result.statistics.word_count,
            "quality_score": result.quality.overall_score,
            "summary": result.summary.summary[:300] if result.summary else None,
        }
    
    def compare_papers(self, sources: List[str]) -> Dict[str, Any]:
        """Compare multiple papers"""
        results = [self.analyze(s) for s in sources]
        
        comparison = {
            "papers": [],
            "common_keywords": set(),
            "statistics_comparison": {},
        }
        
        all_keywords = []
        for r in results:
            comparison["papers"].append({
                "title": r.paper.metadata.title,
                "keywords": r.keywords,
                "word_count": r.statistics.word_count,
                "quality_score": r.quality.overall_score,
            })
            all_keywords.append(set(r.keywords))
        
        # Find common keywords
        if all_keywords:
            comparison["common_keywords"] = list(set.intersection(*all_keywords))
        
        return comparison
