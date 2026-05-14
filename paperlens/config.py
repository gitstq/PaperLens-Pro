"""
PaperLens Configuration Module
配置管理模块
"""

import os
import json
from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any


@dataclass
class PaperLensConfig:
    """PaperLens configuration settings"""
    
    # Output settings
    output_format: str = "markdown"  # markdown, json, html, txt
    output_dir: str = "./paperlens_output"
    
    # Analysis settings
    max_keywords: int = 15
    max_summary_sentences: int = 10
    extract_figures: bool = True
    extract_citations: bool = True
    extract_equations: bool = True
    
    # Language settings
    language: str = "auto"  # auto, en, zh, ja, etc.
    
    # Report settings
    include_toc: bool = True
    include_statistics: bool = True
    include_quality_score: bool = True
    
    # LLM settings (optional, for advanced features)
    llm_backend: Optional[str] = None  # openai, anthropic, ollama
    llm_model: Optional[str] = None
    llm_api_key: Optional[str] = None
    
    # Advanced settings
    chunk_size: int = 1000
    overlap_size: int = 100
    min_keyword_length: int = 3
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary"""
        return {
            "output_format": self.output_format,
            "output_dir": self.output_dir,
            "max_keywords": self.max_keywords,
            "max_summary_sentences": self.max_summary_sentences,
            "extract_figures": self.extract_figures,
            "extract_citations": self.extract_citations,
            "extract_equations": self.extract_equations,
            "language": self.language,
            "include_toc": self.include_toc,
            "include_statistics": self.include_statistics,
            "include_quality_score": self.include_quality_score,
            "llm_backend": self.llm_backend,
            "llm_model": self.llm_model,
            "chunk_size": self.chunk_size,
            "overlap_size": self.overlap_size,
            "min_keyword_length": self.min_keyword_length,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PaperLensConfig":
        """Create config from dictionary"""
        return cls(
            output_format=data.get("output_format", "markdown"),
            output_dir=data.get("output_dir", "./paperlens_output"),
            max_keywords=data.get("max_keywords", 15),
            max_summary_sentences=data.get("max_summary_sentences", 10),
            extract_figures=data.get("extract_figures", True),
            extract_citations=data.get("extract_citations", True),
            extract_equations=data.get("extract_equations", True),
            language=data.get("language", "auto"),
            include_toc=data.get("include_toc", True),
            include_statistics=data.get("include_statistics", True),
            include_quality_score=data.get("include_quality_score", True),
            llm_backend=data.get("llm_backend"),
            llm_model=data.get("llm_model"),
            llm_api_key=data.get("llm_api_key"),
            chunk_size=data.get("chunk_size", 1000),
            overlap_size=data.get("overlap_size", 100),
            min_keyword_length=data.get("min_keyword_length", 3),
        )


class ConfigManager:
    """Configuration manager for PaperLens"""
    
    DEFAULT_CONFIG_NAME = "paperlens.json"
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = self._resolve_config_path(config_path)
        self.config = self._load_config()
    
    def _resolve_config_path(self, config_path: Optional[str]) -> Path:
        """Resolve configuration file path"""
        if config_path:
            return Path(config_path)
        
        # Check common locations
        locations = [
            Path.cwd() / self.DEFAULT_CONFIG_NAME,
            Path.home() / ".paperlens" / self.DEFAULT_CONFIG_NAME,
            Path.home() / ".config" / "paperlens" / self.DEFAULT_CONFIG_NAME,
        ]
        
        for loc in locations:
            if loc.exists():
                return loc
        
        # Default to current directory
        return Path.cwd() / self.DEFAULT_CONFIG_NAME
    
    def _load_config(self) -> PaperLensConfig:
        """Load configuration from file"""
        if self.config_path.exists():
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                return PaperLensConfig.from_dict(data)
            except (json.JSONDecodeError, KeyError):
                pass
        
        return PaperLensConfig()
    
    def save_config(self) -> None:
        """Save configuration to file"""
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(self.config.to_dict(), f, indent=2, ensure_ascii=False)
    
    def update_config(self, **kwargs) -> None:
        """Update configuration values"""
        for key, value in kwargs.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
    
    def reset_config(self) -> None:
        """Reset configuration to defaults"""
        self.config = PaperLensConfig()


# Global config instance
_config_manager: Optional[ConfigManager] = None


def get_config() -> PaperLensConfig:
    """Get global configuration"""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager.config


def set_config_path(config_path: str) -> None:
    """Set configuration file path"""
    global _config_manager
    _config_manager = ConfigManager(config_path)


def init_config(**kwargs) -> PaperLensConfig:
    """Initialize configuration with custom values"""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    
    for key, value in kwargs.items():
        if hasattr(_config_manager.config, key):
            setattr(_config_manager.config, key, value)
    
    return _config_manager.config
