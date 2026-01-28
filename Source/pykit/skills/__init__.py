# PyKit Skills Module
#
# This module provides Claude Code skills bundled with PyKit.
# Skills are markdown documents that teach Claude how to work with PyKit's features.
#

from pathlib import Path
from typing import Optional, Dict, List
import shutil

__all__ = ['get_skill', 'list_skills', 'claude_skill', 'install_claude_skills', 'claude_init']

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


def claude_init(project_dir: Optional[Path] = None,
                force: bool = False,
                include_settings: bool = False,
                include_snippet: bool = False) -> Dict[str, List[Path]]:
    """Initialize Claude Code support for PyKit in your project.

    This is a convenience wrapper that sets up everything needed for Claude Code
    to work effectively with PyKit-based projects. It installs skills and optionally
    template configuration files.

    Args:
        project_dir: The project root directory. If None, uses the current working directory.
        force: If True, overwrite existing files. If False (default), skip existing files.
        include_settings: If True, install example .claude/settings.local.json template.
                         Use this for new projects. Existing settings will not be overwritten
                         unless force=True.
        include_snippet: If True, create .claude/CLAUDE_SNIPPET.md with PyKit documentation
                        snippet that can be added to your project's CLAUDE.md file.

    Returns:
        Dictionary with keys 'skills', 'settings', 'snippet' mapping to lists of installed file paths.

    Example:
        >>> import pykit
        >>> # Simple initialization - just install skills
        >>> pykit.claude_init()
        Installed: /path/to/project/.claude/skills/pykit/modelbase.md
        Installed 1 skill(s) to /path/to/project/.claude/skills/pykit

        >>> # Full setup for new project
        >>> pykit.claude_init(include_settings=True, include_snippet=True)
        Installed: /path/to/project/.claude/skills/pykit/modelbase.md
        Installed 1 skill(s) to /path/to/project/.claude/skills/pykit
        Installed: /path/to/project/.claude/settings.local.json
        Installed: /path/to/project/.claude/CLAUDE_SNIPPET.md

        >>> # Force overwrite everything
        >>> pykit.claude_init(force=True, include_settings=True, include_snippet=True)
    """
    if project_dir is None:
        project_dir = Path.cwd()
    else:
        project_dir = Path(project_dir)

    result: Dict[str, List[Path]] = {
        'skills': [],
        'settings': [],
        'snippet': []
    }

    # Install skills (always)
    result['skills'] = install_claude_skills(project_dir, force)

    # Optionally install settings template
    if include_settings:
        claude_dir = project_dir / '.claude'
        claude_dir.mkdir(parents=True, exist_ok=True)

        settings_target = claude_dir / 'settings.local.json'
        templates_dir = Path(__file__).parent.parent / 'claude_templates'
        settings_source = templates_dir / 'settings.local.json'

        if settings_target.exists() and not force:
            print(f"Skipping {settings_target} (already exists, use force=True to overwrite)")
        else:
            shutil.copy2(settings_source, settings_target)
            result['settings'].append(settings_target)
            print(f"Installed: {settings_target}")

    # Optionally install CLAUDE.md snippet
    if include_snippet:
        claude_dir = project_dir / '.claude'
        claude_dir.mkdir(parents=True, exist_ok=True)

        snippet_target = claude_dir / 'CLAUDE_SNIPPET.md'
        templates_dir = Path(__file__).parent.parent / 'claude_templates'
        snippet_source = templates_dir / 'CLAUDE_SNIPPET.md'

        if snippet_target.exists() and not force:
            print(f"Skipping {snippet_target} (already exists, use force=True to overwrite)")
        else:
            shutil.copy2(snippet_source, snippet_target)
            result['snippet'].append(snippet_target)
            print(f"Installed: {snippet_target}")
            print("\nℹ️  Add the contents of .claude/CLAUDE_SNIPPET.md to your project's CLAUDE.md file")

    # Summary
    total_installed = sum(len(files) for files in result.values())
    if total_installed == 0:
        print("\n✓ No new files installed (everything already exists)")
    else:
        print(f"\n✓ Claude Code initialization complete! Installed {total_installed} file(s)")

    return result
