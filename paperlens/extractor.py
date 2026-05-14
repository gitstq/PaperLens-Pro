"""
PaperLens Extractor Module
信息提取模块 - 关键词、引用、图表提取
"""

import re
import math
from abc import ABC, abstractmethod
from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple, Any


@dataclass
class ExtractionResult:
    """Extraction result container"""
    items: List[Any] = field(default_factory=list)
    confidence: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "items": [i if isinstance(i, dict) else str(i) for i in self.items],
            "confidence": self.confidence,
            "metadata": self.metadata,
        }


class BaseExtractor(ABC):
    """Abstract base extractor"""
    
    @abstractmethod
    def extract(self, text: str) -> ExtractionResult:
        """Extract information from text"""
        pass


class KeywordExtractor(BaseExtractor):
    """
    Keyword extractor using TF-IDF algorithm
    基于TF-IDF算法的关键词提取器
    """
    
    # Common English stop words
    ENGLISH_STOP_WORDS = {
        "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
        "of", "with", "by", "from", "as", "is", "was", "are", "were", "been",
        "be", "have", "has", "had", "do", "does", "did", "will", "would", "could",
        "should", "may", "might", "must", "shall", "can", "need", "dare", "ought",
        "used", "it", "its", "this", "that", "these", "those", "i", "you", "he",
        "she", "we", "they", "what", "which", "who", "whom", "when", "where", "why",
        "how", "all", "each", "every", "both", "few", "more", "most", "other", "some",
        "such", "no", "nor", "not", "only", "own", "same", "so", "than", "too", "very",
        "just", "also", "now", "here", "there", "then", "once", "if", "else", "about",
        "into", "through", "during", "before", "after", "above", "below", "between",
        "under", "again", "further", "while", "any", "our", "your", "their", "my",
        "his", "her", "its", "using", "based", "via", "etc", "within", "without",
    }
    
    # Common Chinese stop words
    CHINESE_STOP_WORDS = {
        "的", "了", "和", "是", "就", "都", "而", "及", "与", "着",
        "或", "一个", "没有", "我们", "你们", "他们", "它们", "这个", "那个",
        "这些", "那些", "之", "以", "为", "于", "上", "下", "中", "在",
        "有", "这", "那", "其", "也", "将", "从", "到", "由", "被",
        "把", "让", "给", "向", "对", "能", "可以", "可能", "应该", "必须",
        "研究", "分析", "方法", "结果", "结论", "进行", "提出", "通过", "使用",
    }
    
    # Academic phrases to filter
    ACADEMIC_PHRASES = {
        "paper", "study", "work", "research", "approach", "method", "result",
        "conclusion", "introduction", "abstract", "section", "figure", "table",
        "论文", "研究", "方法", "结果", "结论", "引言", "摘要", "章节", "图表",
    }
    
    def __init__(
        self,
        max_keywords: int = 15,
        min_length: int = 3,
        max_length: int = 30,
        use_stop_words: bool = True,
    ):
        self.max_keywords = max_keywords
        self.min_length = min_length
        self.max_length = max_length
        self.use_stop_words = use_stop_words
        self._document_freq: Dict[str, int] = {}
        self._total_docs: int = 0
    
    def extract(self, text: str) -> ExtractionResult:
        """Extract keywords from text using TF-IDF"""
        # Tokenize and clean
        tokens = self._tokenize(text)
        
        # Calculate term frequency
        tf = Counter(tokens)
        
        # Calculate TF-IDF scores
        scores = {}
        for term, freq in tf.items():
            # TF component
            tf_score = freq / len(tokens) if tokens else 0
            
            # IDF component (using corpus approximation)
            idf_score = self._calculate_idf(term)
            
            # Combined score
            scores[term] = tf_score * idf_score
        
        # Sort and get top keywords
        sorted_terms = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        keywords = [term for term, score in sorted_terms[:self.max_keywords]]
        
        # Calculate confidence based on score distribution
        confidence = self._calculate_confidence(sorted_terms[:self.max_keywords])
        
        return ExtractionResult(
            items=keywords,
            confidence=confidence,
            metadata={
                "method": "tfidf",
                "total_terms": len(tokens),
                "unique_terms": len(tf),
            }
        )
    
    def _tokenize(self, text: str) -> List[str]:
        """Tokenize text into terms"""
        # Lowercase
        text = text.lower()
        
        # Split into words (handles both English and basic Chinese)
        # English words
        english_words = re.findall(r"[a-z][a-z\-']*[a-z]", text)
        
        # Chinese words (2-4 character combinations)
        chinese_chars = re.findall(r"[\u4e00-\u9fff]+", text)
        chinese_words = []
        for chars in chinese_chars:
            # Generate n-grams for Chinese
            for n in range(2, min(5, len(chars) + 1)):
                for i in range(len(chars) - n + 1):
                    chinese_words.append(chars[i:i+n])
        
        all_words = english_words + chinese_words
        
        # Filter
        filtered = []
        for word in all_words:
            if self.min_length <= len(word) <= self.max_length:
                if self.use_stop_words:
                    if word not in self.ENGLISH_STOP_WORDS and word not in self.CHINESE_STOP_WORDS:
                        if word not in self.ACADEMIC_PHRASES:
                            filtered.append(word)
                else:
                    filtered.append(word)
        
        return filtered
    
    def _calculate_idf(self, term: str) -> float:
        """Calculate IDF score for a term"""
        # Use approximation based on term characteristics
        doc_freq = self._document_freq.get(term, 1)
        
        # Terms with numbers are usually more specific
        has_number = bool(re.search(r"\d", term))
        
        # Terms with hyphens are usually compound terms
        is_compound = "-" in term
        
        # Longer terms are usually more specific
        length_bonus = min(len(term) / 10, 1)
        
        # Base IDF
        base_idf = math.log((self._total_docs + 1) / (doc_freq + 1)) + 1
        
        # Apply bonuses
        if has_number:
            base_idf *= 1.2
        if is_compound:
            base_idf *= 1.1
        base_idf *= (1 + length_bonus * 0.2)
        
        return base_idf
    
    def _calculate_confidence(self, scored_terms: List[Tuple[str, float]]) -> float:
        """Calculate confidence score based on term distribution"""
        if not scored_terms:
            return 0.0
        
        scores = [score for _, score in scored_terms]
        
        # Calculate coefficient of variation
        mean_score = sum(scores) / len(scores)
        if mean_score == 0:
            return 0.0
        
        variance = sum((s - mean_score) ** 2 for s in scores) / len(scores)
        std_dev = math.sqrt(variance)
        cv = std_dev / mean_score
        
        # Higher CV means more distinct top keywords
        confidence = min(cv / 2, 1.0)
        
        return round(confidence, 3)
    
    def add_document(self, text: str) -> None:
        """Add document to corpus for IDF calculation"""
        tokens = set(self._tokenize(text))
        for token in tokens:
            self._document_freq[token] = self._document_freq.get(token, 0) + 1
        self._total_docs += 1


class CitationExtractor(BaseExtractor):
    """
    Citation extractor for academic papers
    学术引用提取器
    """
    
    # Citation patterns
    PATTERNS = [
        # APA style: (Author, Year) or (Author et al., Year)
        r"\(([A-Z][a-z]+(?:\s+et\s+al\.?)?(?:\s*&\s*[A-Z][a-z]+)?),?\s*(\d{4}[a-z]?)\)",
        
        # IEEE style: [1], [2-5], [1,3,5]
        r"\[(\d+(?:-\d+)?(?:,\d+)*)\]",
        
        # Author Year style: Author (Year)
        r"([A-Z][a-z]+(?:\s+et\s+al\.?)?)\s*\((\d{4}[a-z]?)\)",
        
        # Chinese style: （作者，年份）
        r"（([^\)，]+)，?\s*(\d{4}[a-z]?)）",
        
        # DOI
        r"(?:doi:|DOI:|https?://doi\.org/)?(10\.\d{4,}/[^\s\]]+)",
        
        # arXiv
        r"arXiv[:\s]*(\d{4}\.\d{4,5}(?:v\d+)?)",
    ]
    
    def __init__(self, deduplicate: bool = True):
        self.deduplicate = deduplicate
    
    def extract(self, text: str) -> ExtractionResult:
        """Extract citations from text"""
        citations = []
        seen = set()
        
        for pattern in self.PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                citation = self._parse_citation(match)
                if citation:
                    key = citation.get("raw", "")
                    if not self.deduplicate or key not in seen:
                        seen.add(key)
                        citations.append(citation)
        
        confidence = len(citations) / max(len(text.split()) / 100, 1) if citations else 0
        
        return ExtractionResult(
            items=citations,
            confidence=min(confidence, 1.0),
            metadata={
                "total_found": len(citations),
                "unique": len(seen),
            }
        )
    
    def _parse_citation(self, match: re.Match) -> Optional[Dict[str, Any]]:
        """Parse citation match into structured data"""
        groups = match.groups()
        raw = match.group(0)
        
        result = {"raw": raw}
        
        # Check pattern type
        if raw.startswith("["):
            # IEEE style
            result["type"] = "ieee"
            result["numbers"] = self._parse_ieee_numbers(groups[0])
        elif raw.startswith("(") or raw.startswith("（"):
            # APA style
            result["type"] = "apa"
            if len(groups) >= 2:
                result["author"] = groups[0]
                result["year"] = groups[1]
        elif "arxiv" in raw.lower():
            result["type"] = "arxiv"
            result["arxiv_id"] = groups[0] if groups else None
        elif raw.startswith("10."):
            result["type"] = "doi"
            result["doi"] = raw
        else:
            result["type"] = "unknown"
        
        return result
    
    def _parse_ieee_numbers(self, num_str: str) -> List[int]:
        """Parse IEEE citation numbers"""
        numbers = []
        for part in num_str.split(","):
            part = part.strip()
            if "-" in part:
                start, end = part.split("-")
                numbers.extend(range(int(start), int(end) + 1))
            else:
                numbers.append(int(part))
        return numbers


class FigureExtractor(BaseExtractor):
    """
    Figure and table extractor
    图表提取器
    """
    
    # Figure patterns
    FIGURE_PATTERNS = [
        # English
        (r"(Figure|Fig\.?)\s*(\d+)[:\.]?\s*([^\n]{10,200})", "figure"),
        (r"(Table|Tab\.?)\s*(\d+)[:\.]?\s*([^\n]{10,200})", "table"),
        (r"(Equation|Eq\.?)\s*(\d+)[:\.]?\s*([^\n]{5,100})", "equation"),
        
        # Chinese
        (r"(图)\s*(\d+)[:\.]?\s*([^\n]{10,200})", "figure"),
        (r"(表)\s*(\d+)[:\.]?\s*([^\n]{10,200})", "table"),
        (r"(公式)\s*(\d+)[:\.]?\s*([^\n]{5,100})", "equation"),
    ]
    
    def extract(self, text: str) -> ExtractionResult:
        """Extract figures, tables, and equations from text"""
        items = []
        
        for pattern, item_type in self.FIGURE_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                item = {
                    "type": item_type,
                    "id": match.group(2),
                    "caption": match.group(3).strip(),
                    "raw": match.group(0),
                }
                items.append(item)
        
        # Sort by figure/table number
        items.sort(key=lambda x: (x["type"], int(x["id"])))
        
        # Calculate confidence
        total_text_length = len(text)
        expected_figures = total_text_length / 3000  # Rough estimate
        confidence = min(len(items) / max(expected_figures, 1), 1.0)
        
        return ExtractionResult(
            items=items,
            confidence=round(confidence, 3),
            metadata={
                "figures": len([i for i in items if i["type"] == "figure"]),
                "tables": len([i for i in items if i["type"] == "table"]),
                "equations": len([i for i in items if i["type"] == "equation"]),
            }
        )


class EntityExtractor(BaseExtractor):
    """
    Named entity extractor for academic papers
    学术论文命名实体提取器
    """
    
    # Entity patterns
    ENTITY_PATTERNS = {
        "email": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
        "url": r"https?://[^\s<>\"]+",
        "doi": r"10\.\d{4,}/[^\s\]]+",
        "arxiv": r"arXiv[:\s]*\d{4}\.\d{4,5}",
        "isbn": r"ISBN[-\s]?\d[-\s]?\d{4}[-\s]?\d{4}[-\s]?[\dX]",
        "patent": r"(?:Patent|专利)[\s:]*([A-Z]{2}\d+[A-Z]?)",
        "grant": r"(?:Grant|基金)[\s:]*([A-Z0-9\-/]+)",
        "organization": r"(?:University|Institute|Laboratory|Lab|公司|研究院|实验室)[\s\w]+",
    }
    
    def extract(self, text: str) -> ExtractionResult:
        """Extract named entities from text"""
        entities = {}
        
        for entity_type, pattern in self.ENTITY_PATTERNS.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                entities[entity_type] = list(set(matches))
        
        # Flatten for items
        items = []
        for entity_type, values in entities.items():
            for value in values:
                items.append({
                    "type": entity_type,
                    "value": value,
                })
        
        confidence = len(items) / 10 if items else 0  # Normalize
        
        return ExtractionResult(
            items=items,
            confidence=min(confidence, 1.0),
            metadata={
                "entity_types": list(entities.keys()),
                "total_entities": len(items),
            }
        )


class SectionExtractor(BaseExtractor):
    """
    Section structure extractor
    论文结构提取器
    """
    
    # Common section headers
    SECTION_HEADERS = {
        "en": [
            "abstract", "introduction", "related work", "background",
            "method", "methods", "methodology", "approach",
            "experiment", "experiments", "evaluation", "results",
            "discussion", "conclusion", "conclusions", "future work",
            "references", "acknowledgements", "appendix",
        ],
        "zh": [
            "摘要", "引言", "相关工作", "背景",
            "方法", "方法论", "实验", "评估",
            "结果", "讨论", "结论", "未来工作",
            "参考文献", "致谢", "附录",
        ],
    }
    
    def extract(self, text: str) -> ExtractionResult:
        """Extract section structure from text"""
        sections = []
        lines = text.split("\n")
        
        for i, line in enumerate(lines):
            line_stripped = line.strip()
            
            # Check for numbered sections
            num_match = re.match(r"^(\d+(?:\.\d+)*)\s+(.+)$", line_stripped)
            if num_match:
                sections.append({
                    "number": num_match.group(1),
                    "title": num_match.group(2).strip(),
                    "level": num_match.group(1).count(".") + 1,
                    "line": i + 1,
                })
                continue
            
            # Check for common headers
            line_lower = line_stripped.lower()
            for lang_headers in self.SECTION_HEADERS.values():
                for header in lang_headers:
                    if line_lower == header or line_stripped == header:
                        sections.append({
                            "number": "",
                            "title": line_stripped,
                            "level": 1,
                            "line": i + 1,
                        })
                        break
        
        confidence = len(sections) / 10 if sections else 0
        
        return ExtractionResult(
            items=sections,
            confidence=min(confidence, 1.0),
            metadata={
                "total_sections": len(sections),
                "max_depth": max(s["level"] for s in sections) if sections else 0,
            }
        )


class ExtractorFactory:
    """Factory for creating extractors"""
    
    _extractors = {
        "keywords": KeywordExtractor,
        "citations": CitationExtractor,
        "figures": FigureExtractor,
        "entities": EntityExtractor,
        "sections": SectionExtractor,
    }
    
    @classmethod
    def get_extractor(cls, name: str, **kwargs) -> Optional[BaseExtractor]:
        """Get extractor by name"""
        extractor_class = cls._extractors.get(name)
        return extractor_class(**kwargs) if extractor_class else None
    
    @classmethod
    def register_extractor(cls, name: str, extractor_class: type) -> None:
        """Register custom extractor"""
        cls._extractors[name] = extractor_class
    
    @classmethod
    def available_extractors(cls) -> List[str]:
        """Get list of available extractors"""
        return list(cls._extractors.keys())
