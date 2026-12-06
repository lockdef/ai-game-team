#!/bin/bash
# Copy the team into the standalone repo folder (no videos, frames, packs, audio, screenshots).
set -e; SRC=$(cd "$(dirname "$0")" && pwd); DST=${1:-/workspace/ai-game-team}
mkdir -p "$DST"; find "$DST" -mindepth 1 -maxdepth 1 ! -name .git ! -name README.md -exec rm -rf {} +
tar -C "$SRC" -cf - --exclude=video-cache --exclude='*.mp4' --exclude='*.jpg' --exclude='*.png' --exclude='*.tgz' --exclude='*.wav' --exclude='*.ogg' --exclude='*.m4a' --exclude=frames --exclude=__pycache__ --exclude='runs/baseline-008/dry' --exclude='*.out' --exclude=local.env --exclude='*.local.env' . | tar -C "$DST" -xf -
mkdir -p "$DST/parts"; for f in part1.md part2.md part3.md part4.md part5.md; do [ -f "$DST/$f" ] && mv -f "$DST/$f" "$DST/parts/$f"; done; true
# Skills (owner 2026-12-07): copy the game skills from the box (canonical, editable copy) into skills/<name>/,
# and team/skills-draft into skills/drafts/. Text only; binaries, caches and dotfiles are left out.
SK=${SKILLS_SRC:-/home/box/agent-data/workflows}
SKILLS="devin-article-to-game-pipeline game-build-skill-retro art-style-research-to-threejs de-ai-slop-look-review evidence-qa-harness game-audio-audio-studio-mcp deterministic-gameplay-video krita-kritapilot-textures racing-game-feel vrm-avatar-threejs-private-assets"
mkdir -p "$DST/skills"
for n in $SKILLS; do [ -d "$SK/$n" ] || { echo "SKILL MISSING: $SK/$n"; continue; }
  tar -C "$SK" -cf - --exclude=__pycache__ --exclude='.*' --exclude='*.png' --exclude='*.jpg' --exclude='*.mp4' --exclude='*.wav' --exclude='*.ogg' --exclude='*.flac' --exclude='*.tgz' --exclude='*.vrm' --exclude='*.vrma' --exclude='*.glb' --exclude='*.fbx' --exclude='*.unitypackage' --exclude='*.env' "$n" | tar -C "$DST/skills" -xf -; done
[ -d "$DST/skills-draft" ] && { rm -rf "$DST/skills/drafts"; mv "$DST/skills-draft" "$DST/skills/drafts"; }
find "$DST/skills" -type f -size +1M -print -delete | sed 's/^/SKIPPED (>1MB): /'
# Box-only kit and examples (owner 2026-12-07): live copies so a bot without box access can read them.
B=${BUILD_SRC:-/workspace/ai-games-lab-build}
mkdir -p "$DST/tools/opus-look-review" "$DST/examples/009-video"
for f in pack.sh prompt.template.md mode-r0.txt mode-review.txt inspect.mjs; do [ -f "$B/009-look/$f" ] && cp "$B/009-look/$f" "$DST/tools/opus-look-review/"; done
for f in 009-status.md 009-friction.md; do [ -f "$B/$f" ] && cp "$B/$f" "$DST/examples/"; done
cp "$SK/game-build-skill-retro/friction-log.template.md" "$DST/examples/" 2>/dev/null || true
for f in check3.sh cut.sh encode-local.sh mixdown-009.py run-cap.sh run-r5.sh; do [ -f "$B/009-video/$f" ] && cp "$B/009-video/$f" "$DST/examples/009-video/"; done
[ -f "$B/009-deliver/make-final.sh" ] && cp "$B/009-deliver/make-final.sh" "$DST/examples/009-video/"
# Public-repo redaction: tailnet host names, and the Mac machineId anywhere (read from the box team.json, never written here).
# host names come from public-repo-guard.txt (outside the repo), so this script never contains them
PG=${PUBLIC_GUARD:-/home/box/agent-data/public-repo-guard.txt}
if [ -f "$PG" ]; then while IFS= read -r pat; do [ -n "$pat" ] || continue
  rg -l -i -F "$pat" "$DST" --glob '!.git' 2>/dev/null | while read -r f; do PAT="$pat" perl -i -pe 's/\Q$ENV{PAT}\E/<TAILNET_HOST>/gi' "$f"; done; done < "$PG"; fi
MID=$(python3 -c "import json;print(json.load(open('$SRC/team.json')).get('mac_machine_id',''))" 2>/dev/null || true)
if [ -n "$MID" ]; then rg -l -F "$MID" "$DST" --glob '!.git' 2>/dev/null | while read -r f; do
  sed -i "s#$MID#<MAC_MACHINE_ID>#g" "$f"; done
  if rg -q -F "$MID" "$DST" --glob '!.git'; then echo "MACHINE ID still present - refusing"; exit 6; fi; fi
# Name guard (owner rule 2026-12-06): fail if the owner real name or a macOS home-dir path is in the repo.
# Patterns live OUTSIDE the repo so the guard itself does not contain the name.
GUARD=${NAME_GUARD:-/home/box/agent-data/name-guard.txt}
if [ -f "$GUARD" ] && rg -n -i -F -f "$GUARD" "$DST" --glob '!.git' >/dev/null 2>&1; then
  echo "NAME GUARD: owner name or macOS home path found - refusing:"; rg -l -i -F -f "$GUARD" "$DST" --glob '!.git'; exit 9
fi
# Public-repo guard (owner 2026-12-07): the repo is PUBLIC, so the tailnet URL must never be in it.
# Redact any MagicDNS URL that slipped into copied text (e.g. run report drafts), then refuse if anything is left.
# Patterns live OUTSIDE the repo in public-repo-guard.txt.
rg -l -i 'https?://[a-z0-9-]+\.[a-z0-9-]+\.ts\.net' "$DST" --glob '!.git' 2>/dev/null | while read -r f; do
  sed -i -E 's#https?://[A-Za-z0-9-]+\.[A-Za-z0-9-]+\.ts\.net/?#<TAILNET_URL>/#g' "$f"; done
PGUARD=${PUBLIC_GUARD:-/home/box/agent-data/public-repo-guard.txt}
if [ -f "$PGUARD" ] && rg -n -i -F -f "$PGUARD" "$DST" --glob '!.git' >/dev/null 2>&1; then
  echo "PUBLIC GUARD: tailnet URL/host found - refusing:"; rg -n -i -F -f "$PGUARD" "$DST" --glob '!.git'; exit 8
fi
# Wording guard (owner 2026-12-07): banned words (list outside the repo) must never reach the public repo.
WGUARD=${WORDING_GUARD:-/home/box/agent-data/wording-guard.txt}
if [ -f "$WGUARD" ] && rg -n -F -f "$WGUARD" "$DST" --glob '!.git' >/dev/null 2>&1; then
  echo "WORDING GUARD: banned wording found - refusing:"; rg -n -F -f "$WGUARD" "$DST" --glob '!.git'; exit 7
fi
