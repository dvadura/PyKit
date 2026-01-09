# PyKit Skills Module
#
# This module provides Claude Code skills bundled with PyKit.
# Skills are markdown documents that teach Claude how to work with PyKit's features.
#

from pathlib import Path
from typing import Optional, Dict, List

__all__ = ['get_skill', 'list_skills', 'claude_skill', 'install_claude_skills']

# Cache for loaded skills
_skill_cache: Dict[str, str] = {}


def _get_skills_dir() -> Path:
    """Return the path to the skills directory."""
    return Path(__file__).parent


def list_skills() -> list:
    """List all available skill names.

    Returns:
        List of skill names (without .md extension).

    Example:
        >>> import pykit.skills
        >>> pykit.skills.list_skills()
        ['modelbase']
    """
    skills_dir = _get_skills_dir()
    return [f.stem for f in skills_dir.glob('*.md')]


def get_skill(name: str) -> Optional[str]:
    """Get the content of a specific skill by name.

    Args:
        name: Skill name (without .md extension). Use list_skills() to see available skills.

    Returns:
        The skill content as a string, or None if not found.

    Example:
        >>> import pykit.skills
        >>> content = pykit.skills.get_skill('modelbase')
        >>> print(content[:50])
        # PyKit ModelBase Skill
    """
    if name in _skill_cache:
        return _skill_cache[name]

    skill_path = _get_skills_dir() / f'{name}.md'
    if skill_path.exists():
        content = skill_path.read_text(encoding='utf-8')
        _skill_cache[name] = content
        return content
    return None


def claude_skill() -> str:
    """Get the primary PyKit Claude skill for ModelBase classes.

    This is the main skill that teaches Claude how to create and maintain
    Python classes using PyKit's metaclass-based JSON configuration system.

    Returns:
        The ModelBase skill content as a markdown string.

    Example:
        >>> import pykit
        >>> skill = pykit.claude_skill()
        >>> # Use this in Claude Code by adding to context or as a skill file
    """
    content = get_skill('modelbase')
    if content is None:
        raise FileNotFoundError("ModelBase skill not found in pykit package")
    return content


def install_claude_skills(project_dir: Optional[Path] = None, force: bool = False) -> List[Path]:
    """Install PyKit's bundled Claude Code skills into a project's .claude/skills/pykit/ directory.

    This copies all PyKit skill files to the project's Claude Code skills directory,
    namespaced under 'pykit/' to avoid conflicts with other skills.

    Args:
        project_dir: The project root directory. If None, uses the current working directory.
        force: If True, overwrite existing skill files. If False (default), skip existing files.

    Returns:
        List of paths to installed skill files.

    Raises:
        OSError: If the skills directory cannot be created.

    Example:
        >>> import pykit
        >>> # Install to current project
        >>> installed = pykit.install_claude_skills()
        >>> print(f"Installed {len(installed)} skills")
        Installed 1 skills

        >>> # Install to specific project
        >>> from pathlib import Path
        >>> installed = pykit.install_claude_skills(Path('/path/to/project'))

        >>> # Force overwrite existing skills
        >>> installed = pykit.install_claude_skills(force=True)
    """
    if project_dir is None:
        project_dir = Path.cwd()
    else:
        project_dir = Path(project_dir)

    # Create .claude/skills/pykit/ directory
    skills_target_dir = project_dir / '.claude' / 'skills' / 'pykit'
    skills_target_dir.mkdir(parents=True, exist_ok=True)

    installed_files: List[Path] = []
    source_dir = _get_skills_dir()

    for skill_file in source_dir.glob('*.md'):
        target_file = skills_target_dir / skill_file.name

        if target_file.exists() and not force:
            print(f"Skipping {target_file} (already exists, use force=True to overwrite)")
            continue

        content = skill_file.read_text(encoding='utf-8')
        target_file.write_text(content, encoding='utf-8')
        installed_files.append(target_file)
        print(f"Installed: {target_file}")

    if not installed_files:
        print("No new skills installed.")
    else:
        print(f"\nInstalled {len(installed_files)} skill(s) to {skills_target_dir}")

    return installed_files
