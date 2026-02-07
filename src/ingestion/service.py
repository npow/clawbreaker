"""Skill ingestion service"""

import os
import re
import yaml
import tempfile
from pathlib import Path
from typing import Optional
from datetime import datetime
from git import Repo
import shutil

from ..models.skill import Skill, SkillMetadata, ToolDefinition
from ..config import settings


class SkillIngestionService:
    """Service for fetching and parsing OpenClaw skills"""
    
    def __init__(self):
        self.temp_dir = Path(tempfile.gettempdir()) / "claw-breaker"
        self.temp_dir.mkdir(exist_ok=True)
    
    def fetch_skill(self, source_type: str, source: str) -> Skill:
        """
        Fetch a skill from GitHub or local path
        
        Args:
            source_type: "github" or "local"
            source: GitHub URL or local path
            
        Returns:
            Parsed Skill object
        """
        if source_type == "github":
            return self._fetch_from_github(source)
        elif source_type == "local":
            return self._fetch_from_local(source)
        else:
            raise ValueError(f"Unknown source type: {source_type}")
    
    def _fetch_from_github(self, url: str) -> Skill:
        """Clone GitHub repository or Gist and parse skill"""
        # Handle GitHub Gists
        if "gist.github.com" in url:
            return self._fetch_from_gist(url)
        
        # Handle GitHub repository URLs - extract repo URL and subdirectory
        # Examples:
        # - https://github.com/user/repo/tree/main/skills/1password -> repo: user/repo, subdir: skills/1password
        # - https://github.com/user/repo -> repo: user/repo, subdir: None
        
        # Normalize URL
        url = url.replace("https://github.com/", "").replace("http://github.com/", "")
        
        # Split into repo and path
        parts = url.split("/")
        if len(parts) < 2:
            raise ValueError(f"Invalid GitHub URL: {url}")
        
        repo_owner = parts[0]
        repo_name = parts[1]
        
        # Check if there's a subdirectory (tree/branch/path)
        subdir = None
        if len(parts) > 3 and parts[2] == "tree":
            # Format: owner/repo/tree/branch/path/to/skill
            subdir = Path(*parts[4:]) if len(parts) > 4 else None
        
        # Clone the full repository
        repo_url = f"https://github.com/{repo_owner}/{repo_name}.git"
        clone_path = self.temp_dir / repo_name
        
        # Clone repository
        if clone_path.exists():
            shutil.rmtree(clone_path)
        
        repo = Repo.clone_from(repo_url, clone_path)
        
        # If subdirectory specified, parse from that subdirectory
        if subdir:
            skill_path = clone_path / subdir
            if not skill_path.exists():
                raise ValueError(f"Subdirectory not found: {subdir} in {repo_url}")
            return self._parse_skill_directory(skill_path, source_url=url, source_path=str(skill_path))
        else:
            # Parse from root
            return self._parse_skill_directory(clone_path, source_url=url, source_path=str(clone_path))
    
    def _fetch_from_gist(self, url: str) -> Skill:
        """Clone GitHub Gist and parse skill"""
        # Gist URL format: https://gist.github.com/user/gist-id
        # Clone URL format: https://gist.github.com/user/gist-id.git
        
        # Extract user and gist ID
        url = url.replace("https://gist.github.com/", "").replace("http://gist.github.com/", "")
        parts = url.split("/")
        
        if len(parts) < 2:
            raise ValueError(f"Invalid Gist URL: {url}")
        
        gist_user = parts[0]
        gist_id = parts[1].split(".")[0]  # Remove .git if present
        
        # Clone the Gist
        gist_url = f"https://gist.github.com/{gist_user}/{gist_id}.git"
        clone_path = self.temp_dir / f"gist-{gist_id}"
        
        # Clone Gist
        if clone_path.exists():
            shutil.rmtree(clone_path)
        
        repo = Repo.clone_from(gist_url, clone_path)
        
        # Parse from root (Gists are typically single-file repos)
        return self._parse_skill_directory(clone_path, source_url=url, source_path=str(clone_path))
    
    def _fetch_from_local(self, path: str) -> Skill:
        """Parse skill from local directory"""
        skill_path = Path(path)
        if not skill_path.exists():
            raise ValueError(f"Skill path does not exist: {path}")
        
        return self._parse_skill_directory(skill_path, source_path=str(skill_path))
    
    def _parse_skill_directory(self, skill_dir: Path, source_url: Optional[str] = None, 
                              source_path: Optional[str] = None) -> Skill:
        """Parse skill from directory"""
        skill_md_path = skill_dir / "SKILL.md"
        
        if not skill_md_path.exists():
            # Try to find SKILL.md in subdirectories
            for subdir in skill_dir.iterdir():
                if subdir.is_dir():
                    potential_skill_md = subdir / "SKILL.md"
                    if potential_skill_md.exists():
                        skill_md_path = potential_skill_md
                        break
        
        if not skill_md_path.exists():
            raise ValueError(f"SKILL.md not found in {skill_dir}")
        
        # Read and parse SKILL.md
        with open(skill_md_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Extract frontmatter and instructions
        frontmatter, instructions = self._parse_skill_md(content)
        
        # Extract metadata
        metadata = self._extract_metadata(frontmatter)
        
        # Extract tools (if any)
        tools = self._extract_tools(skill_dir)
        
        # Create normalized representation
        normalized = self._normalize_skill(metadata, instructions, tools)
        
        return Skill(
            name=metadata.name,
            description=metadata.description,
            source_url=source_url,
            source_path=source_path,
            instructions=instructions,
            metadata=metadata,
            tools=tools,
            normalized_representation=normalized,
            fetched_at=datetime.now()
        )
    
    def _parse_skill_md(self, content: str) -> tuple[dict, str]:
        """Parse SKILL.md frontmatter and instructions"""
        # Match YAML frontmatter
        frontmatter_pattern = r"^---\s*\n(.*?)\n---\s*\n(.*)$"
        match = re.match(frontmatter_pattern, content, re.DOTALL)
        
        if match:
            frontmatter_str = match.group(1)
            instructions = match.group(2)
            
            # Parse YAML (handle single-line JSON metadata)
            try:
                frontmatter = yaml.safe_load(frontmatter_str)
            except yaml.YAMLError:
                # Try parsing as single-line JSON
                metadata_match = re.search(r'metadata:\s*({.*?})', frontmatter_str, re.DOTALL)
                if metadata_match:
                    import json
                    frontmatter = yaml.safe_load(frontmatter_str.replace(metadata_match.group(1), "METADATA_PLACEHOLDER"))
                    frontmatter["metadata"] = json.loads(metadata_match.group(1))
                else:
                    frontmatter = {}
        else:
            # No frontmatter, treat entire content as instructions
            frontmatter = {}
            instructions = content
        
        return frontmatter, instructions
    
    def _extract_metadata(self, frontmatter: dict) -> SkillMetadata:
        """Extract metadata from frontmatter"""
        name = frontmatter.get("name", "unknown")
        description = frontmatter.get("description", "")
        
        # Extract OpenClaw-specific metadata
        openclaw_meta = frontmatter.get("metadata", {}).get("openclaw", {}) if isinstance(frontmatter.get("metadata"), dict) else {}
        
        return SkillMetadata(
            name=name,
            description=description,
            homepage=frontmatter.get("homepage") or openclaw_meta.get("homepage"),
            user_invocable=frontmatter.get("user-invocable", True),
            disable_model_invocation=frontmatter.get("disable-model-invocation", False),
            command_dispatch=frontmatter.get("command-dispatch"),
            command_tool=frontmatter.get("command-tool"),
            command_arg_mode=frontmatter.get("command-arg-mode"),
            openclaw_requires=openclaw_meta.get("requires")
        )
    
    def _extract_tools(self, skill_dir: Path) -> list[ToolDefinition]:
        """Extract tool definitions from skill directory"""
        tools = []
        
        # Look for tool definitions in various formats
        # This is a simplified version - real implementation would parse OpenClaw tool definitions
        tool_files = list(skill_dir.glob("**/*.tool.*")) + list(skill_dir.glob("**/tools.*"))
        
        for tool_file in tool_files:
            # Parse tool definitions (implementation depends on format)
            pass
        
        return tools
    
    def _normalize_skill(self, metadata: SkillMetadata, instructions: str, tools: list) -> str:
        """Create normalized representation of skill"""
        return f"""
SKILL: {metadata.name}
DESCRIPTION: {metadata.description}
INSTRUCTIONS:
{instructions}
TOOLS: {len(tools)} tools available
"""
