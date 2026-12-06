# Print every skill's "Known gaps / to verify next build" list (the brush-up agenda) and the last changelog line.
# usage: python skill_gaps.py <skills_root>     e.g. /workspace/ai-games-lab-build/skills-draft
import os, re, sys
root = sys.argv[1]
for d in sorted(os.listdir(root)):
    p = os.path.join(root, d, 'SKILL.md')
    if not os.path.isfile(p): continue
    t = open(p, encoding='utf-8').read()
    m = re.search(r'^## Known gaps / to verify next build\n(.*?)(?=^## |\Z)', t, re.M | re.S)
    gaps = [l for l in (m.group(1) if m else '').splitlines() if l.startswith('- ')]
    cl = os.path.join(root, d, 'CHANGELOG.md'); last = ''
    if os.path.isfile(cl):
        ls = [l for l in open(cl, encoding='utf-8') if l.startswith('- ')]; last = ls[-1].strip() if ls else ''
    print(f'\n## {d}  ({len(gaps)} open)' + (f'\n  last: {last}' if last else ''))
    for g in gaps: print('  ' + g[:200])
    if not m: print('  !! missing "Known gaps / to verify next build" section')
