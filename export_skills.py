#!/usr/bin/env python3
"""
Claude Skills를 다른 AI Agent용으로 변환하는 스크립트
"""
import os
from pathlib import Path

def merge_skills_to_single_file(output_format='markdown'):
    """
    모든 Skills를 하나의 파일로 병합

    Args:
        output_format: 'markdown', 'json', 'text'
    """
    skills_dir = Path('.claude/skills')

    if not skills_dir.exists():
        print("Skills directory not found!")
        return

    output_file = f'SAP_RAP_SKILLS.{output_format}'

    with open(output_file, 'w', encoding='utf-8') as out:
        if output_format == 'markdown':
            out.write("# SAP RAP Development Skills\n\n")
            out.write("이 문서는 Claude Code Skills를 다른 AI Agent에서 사용하기 위해 병합한 것입니다.\n\n")
            out.write("---\n\n")

        # 모든 Skill 디렉토리 순회
        for skill_dir in sorted(skills_dir.iterdir()):
            if skill_dir.is_dir():
                skill_md = skill_dir / 'SKILL.md'
                if skill_md.exists():
                    print(f"Processing: {skill_dir.name}")

                    with open(skill_md, 'r', encoding='utf-8') as f:
                        content = f.read()

                    if output_format == 'markdown':
                        out.write(f"\n\n{'='*80}\n")
                        out.write(f"# Skill: {skill_dir.name}\n")
                        out.write(f"{'='*80}\n\n")
                        out.write(content)
                        out.write("\n\n")

    print(f"\n[OK] Skills merged to: {output_file}")
    print(f"     Total size: {os.path.getsize(output_file) / 1024:.1f} KB")

def export_for_github_copilot():
    """GitHub Copilot용 instructions 생성"""
    skills_dir = Path('.claude/skills')
    steering_dir = Path('.kiro/steering')
    output_file = '.github/copilot-instructions.md'

    os.makedirs('.github', exist_ok=True)

    with open(output_file, 'w', encoding='utf-8') as out:
        out.write("# GitHub Copilot Instructions for SAP RAP Development\n\n")
        out.write("> Auto-generated from Claude Code Skills and Kiro Steering Files\n\n")

        # Kiro Steering 파일들 먼저 추가 (핵심 가이드)
        if steering_dir.exists():
            out.write("## Core Guidelines\n\n")
            for steering_file in sorted(steering_dir.glob('*.md')):
                print(f"Processing steering: {steering_file.name}")
                with open(steering_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # YAML front matter 제거
                    if content.startswith('---'):
                        parts = content.split('---', 2)
                        if len(parts) >= 3:
                            content = parts[2].strip()

                    out.write(content)
                    out.write("\n\n---\n\n")

        # Skills 추가
        out.write("## Detailed Skills\n\n")
        for skill_dir in sorted(skills_dir.iterdir()):
            if skill_dir.is_dir():
                skill_md = skill_dir / 'SKILL.md'
                if skill_md.exists():
                    print(f"Processing skill: {skill_dir.name}")
                    with open(skill_md, 'r', encoding='utf-8') as f:
                        # YAML front matter 제거
                        content = f.read()
                        if content.startswith('---'):
                            parts = content.split('---', 2)
                            if len(parts) >= 3:
                                content = parts[2].strip()

                        out.write(content)
                        out.write("\n\n---\n\n")

    print(f"[OK] GitHub Copilot instructions created: {output_file}")

def export_for_cursor():
    """Cursor용 .cursorrules 생성"""
    skills_dir = Path('.claude/skills')
    steering_dir = Path('.kiro/steering')
    output_file = '.cursorrules'

    with open(output_file, 'w', encoding='utf-8') as out:
        out.write("# SAP RAP Development Rules for Cursor\n\n")
        out.write("You are an expert in SAP ABAP RAP (RESTful Application Programming Model) development.\n\n")
        out.write("Follow these core guidelines and skills:\n\n")
        out.write("---\n\n")

        # Kiro Steering 파일들 먼저 추가 (핵심 가이드)
        if steering_dir.exists():
            out.write("## Core Guidelines\n\n")
            for steering_file in sorted(steering_dir.glob('*.md')):
                print(f"Processing steering: {steering_file.name}")
                with open(steering_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # YAML front matter 제거
                    if content.startswith('---'):
                        parts = content.split('---', 2)
                        if len(parts) >= 3:
                            content = parts[2].strip()

                    out.write(content)
                    out.write("\n\n---\n\n")

        # Skills 추가
        out.write("## Detailed Skills\n\n")
        for skill_dir in sorted(skills_dir.iterdir()):
            if skill_dir.is_dir():
                skill_md = skill_dir / 'SKILL.md'
                if skill_md.exists():
                    print(f"Processing skill: {skill_dir.name}")
                    with open(skill_md, 'r', encoding='utf-8') as f:
                        content = f.read()
                        # YAML front matter 제거
                        if content.startswith('---'):
                            parts = content.split('---', 2)
                            if len(parts) >= 3:
                                content = parts[2].strip()

                        out.write(content)
                        out.write("\n\n---\n\n")

    print(f"[OK] Cursor rules created: {output_file}")

def export_for_windsurf():
    """Windsurf용 .windsurfrules 생성"""
    skills_dir = Path('.claude/skills')
    steering_dir = Path('.kiro/steering')
    output_file = '.windsurfrules'

    with open(output_file, 'w', encoding='utf-8') as out:
        out.write("# SAP RAP Development Rules for Windsurf\n\n")

        # Kiro Steering 파일들 먼저 추가 (핵심 가이드)
        if steering_dir.exists():
            out.write("## Core Guidelines\n\n")
            for steering_file in sorted(steering_dir.glob('*.md')):
                print(f"Processing steering: {steering_file.name}")
                with open(steering_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if content.startswith('---'):
                        parts = content.split('---', 2)
                        if len(parts) >= 3:
                            content = parts[2].strip()

                    out.write(content)
                    out.write("\n\n")

        # Skills 추가
        out.write("## Detailed Skills\n\n")
        for skill_dir in sorted(skills_dir.iterdir()):
            if skill_dir.is_dir():
                skill_md = skill_dir / 'SKILL.md'
                if skill_md.exists():
                    print(f"Processing skill: {skill_dir.name}")
                    with open(skill_md, 'r', encoding='utf-8') as f:
                        content = f.read()
                        if content.startswith('---'):
                            parts = content.split('---', 2)
                            if len(parts) >= 3:
                                content = parts[2].strip()

                        out.write(content)
                        out.write("\n\n")

    print(f"[OK] Windsurf rules created: {output_file}")

def main():
    print("SAP RAP Skills Exporter")
    print("=" * 50)
    print("\n선택하세요:")
    print("1. 단일 Markdown 파일로 병합 (범용)")
    print("2. GitHub Copilot용 변환 (.github/copilot-instructions.md)")
    print("3. Cursor용 변환 (.cursorrules)")
    print("4. Windsurf용 변환 (.windsurfrules)")
    print("5. 모두 실행")

    choice = input("\n선택 (1-5): ").strip()

    if choice == '1':
        merge_skills_to_single_file('markdown')
    elif choice == '2':
        export_for_github_copilot()
    elif choice == '3':
        export_for_cursor()
    elif choice == '4':
        export_for_windsurf()
    elif choice == '5':
        merge_skills_to_single_file('markdown')
        export_for_github_copilot()
        export_for_cursor()
        export_for_windsurf()
        print("\n[OK] All exports completed!")
    else:
        print("[ERROR] Invalid choice")

if __name__ == '__main__':
    main()
