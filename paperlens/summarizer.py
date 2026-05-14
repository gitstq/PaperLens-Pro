"""
PaperLens Summarizer Module
论文摘要生成模块
"""

import re
import math
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Any
from collections import Counter


@dataclass
class SummaryResult:
    """Summary result container"""
    summary: str
    key_points: List[str] = field(default_factory=list)
    word_count: int = 0
    compression_ratio: float = 0.0
    confidence: float = 0.0
    method: str = "extractive"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "summary": self.summary,
            "key_points": self.key_points,
            "word_count": self.word_count,
            "compression_ratio": self.compression_ratio,
            "confidence": self.confidence,
            "method": self.method,
        }


class BaseSummarizer(ABC):
    """Abstract base summarizer"""
    
    @abstractmethod
    def summarize(self, text: str, max_sentences: int = 10) -> SummaryResult:
        """Generate summary from text"""
        pass


class ExtractiveSummarizer(BaseSummarizer):
    """
    Extractive summarizer using TextRank-like algorithm
    基于TextRank算法的抽取式摘要生成器
    """
    
    # Sentence boundary patterns
    SENTENCE_PATTERN = r"(?<=[.!?。！？])\s+(?=[A-Z\u4e00-\u9fff])"
    
    # Important sentence indicators
    IMPORTANCE_INDICATORS = [
        "conclude", "conclusion", "show", "demonstrate", "prove",
        "find", "finding", "result", "propose", "present",
        "contribution", "novel", "new", "first", "important",
        "significant", "key", "main", "primary", "achieve",
        "结论", "表明", "证明", "发现", "结果", "提出",
        "贡献", "新颖", "首次", "重要", "显著", "关键",
    ]
    
    def __init__(
        self,
        min_sentence_length: int = 20,
        max_sentence_length: int = 500,
        damping_factor: float = 0.85,
        max_iterations: int = 50,
        convergence_threshold: float = 0.0001,
    ):
        self.min_sentence_length = min_sentence_length
        self.max_sentence_length = max_sentence_length
        self.damping_factor = damping_factor
        self.max_iterations = max_iterations
        self.convergence_threshold = convergence_threshold
    
    def summarize(self, text: str, max_sentences: int = 10) -> SummaryResult:
        """Generate extractive summary"""
        # Split into sentences
        sentences = self._split_sentences(text)
        
        if not sentences:
            return SummaryResult(summary="", method="extractive")
        
        # Filter sentences
        valid_sentences = [
            s for s in sentences
            if self.min_sentence_length <= len(s) <= self.max_sentence_length
        ]
        
        if not valid_sentences:
            valid_sentences = sentences[:max_sentences]
        
        # Calculate sentence scores using TextRank
        scores = self._calculate_scores(valid_sentences)
        
        # Select top sentences
        ranked = sorted(enumerate(valid_sentences), key=lambda x: scores[x[0]], reverse=True)
        selected = sorted(ranked[:max_sentences], key=lambda x: x[0])  # Maintain order
        
        # Build summary
        summary_sentences = [s for _, s in selected]
        summary = " ".join(summary_sentences)
        
        # Extract key points
        key_points = self._extract_key_points(summary_sentences)
        
        # Calculate metrics
        original_words = len(text.split())
        summary_words = len(summary.split())
        compression = summary_words / original_words if original_words > 0 else 0
        
        return SummaryResult(
            summary=summary,
            key_points=key_points,
            word_count=summary_words,
            compression_ratio=round(compression, 3),
            confidence=self._calculate_confidence(scores, selected),
            method="extractive_textrank",
        )
    
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        # Handle common abbreviations
        text = re.sub(r"\b(?:Dr|Mr|Mrs|Ms|Prof|etc|vs|e\.g|i\.e)\.", lambda m: m.group(0).replace(".", "<DOT>"), text)
        
        # Split on sentence boundaries
        sentences = re.split(self.SENTENCE_PATTERN, text)
        
        # Restore abbreviations
        sentences = [s.replace("<DOT>", ".") for s in sentences]
        
        # Clean up
        sentences = [s.strip() for s in sentences if s.strip()]
        
        return sentences
    
    def _calculate_scores(self, sentences: List[str]) -> Dict[int, float]:
        """Calculate sentence scores using TextRank algorithm"""
        n = len(sentences)
        if n == 0:
            return {}
        
        # Build similarity matrix
        similarity_matrix = [[0.0] * n for _ in range(n)]
        
        for i in range(n):
            for j in range(i + 1, n):
                sim = self._sentence_similarity(sentences[i], sentences[j])
                similarity_matrix[i][j] = sim
                similarity_matrix[j][i] = sim
        
        # Initialize scores
        scores = {i: 1.0 for i in range(n)}
        
        # Power iteration
        for _ in range(self.max_iterations):
            new_scores = {}
            for i in range(n):
                score_sum = sum(
                    similarity_matrix[i][j] * scores[j] / sum(similarity_matrix[j])
                    for j in range(n) if i != j and sum(similarity_matrix[j]) > 0
                )
                new_scores[i] = (1 - self.damping_factor) + self.damping_factor * score_sum
            
            # Check convergence
            diff = sum(abs(new_scores[i] - scores[i]) for i in range(n))
            scores = new_scores
            
            if diff < self.convergence_threshold:
                break
        
        return scores
    
    def _sentence_similarity(self, sent1: str, sent2: str) -> float:
        """Calculate similarity between two sentences"""
        # Tokenize
        words1 = set(self._tokenize(sent1))
        words2 = set(self._tokenize(sent2))
        
        if not words1 or not words2:
            return 0.0
        
        # Jaccard similarity
        intersection = words1 & words2
        union = words1 | words2
        
        return len(intersection) / len(union)
    
    def _tokenize(self, text: str) -> List[str]:
        """Tokenize text into words"""
        # Lowercase
        text = text.lower()
        
        # Extract words
        words = re.findall(r"[a-z]+|[\u4e00-\u9fff]+", text)
        
        return words
    
    def _extract_key_points(self, sentences: List[str]) -> List[str]:
        """Extract key points from summary sentences"""
        key_points = []
        
        for sentence in sentences:
            # Check for importance indicators
            for indicator in self.IMPORTANCE_INDICATORS:
                if indicator.lower() in sentence.lower():
                    # Extract the key statement
                    key_points.append(sentence.strip())
                    break
        
        # If no indicators found, use first few sentences
        if not key_points and sentences:
            key_points = sentences[:3]
        
        return key_points[:5]  # Limit to 5 key points
    
    def _calculate_confidence(self, scores: Dict[int, float], selected: List[Tuple[int, str]]) -> float:
        """Calculate confidence score"""
        if not selected or not scores:
            return 0.0
        
        # Average score of selected sentences
        selected_scores = [scores[idx] for idx, _ in selected]
        avg_score = sum(selected_scores) / len(selected_scores)
        
        # Normalize to 0-1 range
        confidence = min(avg_score / 2, 1.0)  # Assuming max score around 2
        
        return round(confidence, 3)


class AbstractiveSummarizer(BaseSummarizer):
    """
    Abstractive summarizer (placeholder for LLM integration)
    抽象式摘要生成器（LLM集成占位）
    """
    
    def __init__(
        self,
        llm_backend: Optional[str] = None,
        llm_model: Optional[str] = None,
        api_key: Optional[str] = None,
    ):
        self.llm_backend = llm_backend
        self.llm_model = llm_model
        self.api_key = api_key
    
    def summarize(self, text: str, max_sentences: int = 10) -> SummaryResult:
        """Generate abstractive summary using LLM"""
        # Fall back to extractive if no LLM configured
        if not self.llm_backend:
            return ExtractiveSummarizer().summarize(text, max_sentences)
        
        # LLM integration would go here
        # For now, return extractive summary
        result = ExtractiveSummarizer().summarize(text, max_sentences)
        result.method = "abstractive_llm_fallback"
        return result


class PaperSummarizer:
    """
    Main paper summarizer combining multiple strategies
    论文摘要主类
    """
    
    def __init__(
        self,
        max_summary_sentences: int = 10,
        max_key_points: int = 5,
        include_structure: bool = True,
        llm_backend: Optional[str] = None,
    ):
        self.max_summary_sentences = max_summary_sentences
        self.max_key_points = max_key_points
        self.include_structure = include_structure
        
        self.extractive = ExtractiveSummarizer()
        self.abstractive = AbstractiveSummarizer(llm_backend=llm_backend)
    
    def summarize(self, text: str) -> SummaryResult:
        """Generate comprehensive paper summary"""
        # Generate extractive summary
        result = self.extractive.summarize(text, self.max_summary_sentences)
        
        # Add structure if requested
        if self.include_structure:
            structure = self._extract_structure(text)
            result.key_points = structure + result.key_points[:self.max_key_points]
        
        return result
    
    def summarize_section(self, text: str, section_name: str) -> SummaryResult:
        """Summarize a specific section"""
        result = self.extractive.summarize(text, max_sentences=5)
        result.key_points.insert(0, f"[{section_name}]")
        return result
    
    def _extract_structure(self, text: str) -> List[str]:
        """Extract paper structure highlights"""
        structure = []
        
        # Extract abstract
        abstract_match = re.search(
            r"(?:Abstract|摘要)[\s:\n]*(.+?)(?=\n\n|\n(?:Introduction|引言|1\.))",
            text, re.DOTALL | re.IGNORECASE
        )
        if abstract_match:
            abstract = abstract_match.group(1).strip()[:200]
            structure.append(f"📋 Abstract: {abstract}...")
        
        # Extract conclusion
        conclusion_match = re.search(
            r"(?:Conclusion|Conclusions|结论)[\s:\n]*(.+?)(?=\n\n|\n(?:References|参考文献|Acknowledgement))",
            text, re.DOTALL | re.IGNORECASE
        )
        if conclusion_match:
            conclusion = conclusion_match.group(1).strip()[:200]
            structure.append(f"🎯 Conclusion: {conclusion}...")
        
        return structure


def summarize_paper(text: str, max_sentences: int = 10) -> SummaryResult:
    """Convenience function to summarize paper"""
    summarizer = PaperSummarizer(max_summary_sentences=max_sentences)
    return summarizer.summarize(text)
