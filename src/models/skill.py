"""Skill data models"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Any
from datetime import datetime


@dataclass
class ToolDefinition:
    """Definition of a tool available to the skill"""
    name: str
    description: str
    parameters: Dict[str, Any]
    required: List[str] = None


@dataclass
class SkillMetadata:
    """Metadata extracted from SKILL.md frontmatter"""
    name: str
    description: str
    homepage: Optional[str] = None
    user_invocable: bool = True
    disable_model_invocation: bool = False
    command_dispatch: Optional[str] = None
    command_tool: Optional[str] = None
    command_arg_mode: Optional[str] = None
    openclaw_requires: Optional[Dict[str, Any]] = None


@dataclass
class Skill:
    """Represents an OpenClaw skill"""
    name: str
    description: str
    source_url: Optional[str] = None
    source_path: Optional[str] = None
    instructions: str = ""  # Content of SKILL.md
    metadata: Optional[SkillMetadata] = None
    tools: List[ToolDefinition] = None
    normalized_representation: str = ""
    fetched_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.tools is None:
            self.tools = []
        if self.metadata is None:
            self.metadata = SkillMetadata(
                name=self.name,
                description=self.description
            )
