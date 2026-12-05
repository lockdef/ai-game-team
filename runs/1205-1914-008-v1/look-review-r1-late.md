BLOCKED: I couldn't write ~/ai-games-lab-work/team/1205-1914-008-v1/look-review.md. That folder is outside the one directory this session may write to, and the session can't prompt for permission. The review itself is finished; the full file content is below, ready to save as-is.

# look-review — 藍摺り夕釣り (008 r1)

Opened as images: contact.jpg, desktop-title/-waiting/-fight/-dusk/-result.jpg (1280×720), mobile-title/-result.jpg (390×844). Read: index.html, style.css, print-shader.js, both method notes. main.js is not in the pack, so fixes in it name the element, not a function. Web search was denied, so references come from the method notes or from well-known works and games. They were not re-checked online.

## BRIEF

### Fonts (3 families, one face per role)
| Role | Face | Reason | Source |
|---|---|---|---|
| Display (題箋, cue, 釣りあげた！, seals) | Yuji Syuku 400 | Brush-written forms with blunt, cut-looking ends, like hand-cut cartouche lettering. Use at 14px or larger only. | https://fonts.google.com/specimen/Yuji+Syuku |
| HUD numbers (時刻, 尾, cm, 点) | Zen Antique 400 | Old-letterpress Mincho figures with bracketed serifs, from the same era as the print. Holds up at 20–24px on paper. | https://fonts.google.com/specimen/Zen+Antique |
| JP heading (h2, labels, buttons) | Shippori Mincho B1 800 | High-contrast Mincho with soft stroke ends that sit well with the sumi key-line. The 800 weight carries 12px labels. | https://fonts.google.com/specimen/Shippori+Mincho+B1 |
| JP body (あそびかた, flavor, list rows) | Shippori Mincho B1 500 | Same family, so one voice. 500 for 13–16px running text. | https://fonts.google.com/specimen/Shippori+Mincho+B1 |

Minimum sizes: 12px for static labels (B1 800, #1e1f26 on #efe6d2, about 13:1). Anything read mid-action: 20px or larger.

### Palette (6)
墨 #1e1f26 lines/text · 濃藍 #1d3557 top band, near water, horizon · 藍 #2f5d8a sea, mountains · 浅葱 #8fb3c9 far planes, kasumi · 生成り #efe6d2 paper, UI, crest lines, reserved shapes · 紅 #b8322a torii, float, seals, dusk band (at most 3% of the frame).
Ochre #c8a464 is retired (fix 8). Tints only as alpha of these six; no new hue.

### Banned looks
1. Full-height smooth sky or sea ramps through neutral grey. Bokashi is a narrow, ragged band that ends in paper.
2. Glow, bloom, soft or blurred shadows, feathered alpha shapes.
3. Telop text (white fill + thick black stroke + coloured drop shadow), gradient text, any offset over 2px.
4. Web-UI furniture: rounded cards, pills, glassmorphism, neo-brutalist hard-shadow buttons, emoji.
5. Off-palette hue or cel-step shading: purple, teal, neon, rainbow, or a second warm hue next to beni.

### JP copy
| Where | Copy | Pattern — cited source |
|---|---|---|
| 題箋 | 藍摺り夕釣り | keep |
| 副題 | 湾内 夕照 (was 湾内夕景) | place + 夕照, the Eight Views title form — Hiroshige 近江八景「瀬田夕照」 (artwork) |
| Tagline | 夕まずめ、大物の気配。 | short noun-stop + 。, no 〜しよう！ — MOTHER2「おとなも こどもも おねーさんも。」 |
| Menu | はじめる／あそびかた／もどる | hiragana dictionary-form verbs — ポケットモンスター 赤・緑「さいしょから はじめる」 |
| HUD | 時刻 16:30／釣果 3尾／時合／力 | short noun label + number + counter, one word per concept — マリオカート8 デラックス term set (notes §2) |
| HUD shouts | アタリ！／掛かった！／空アワセ／巻け！／その調子 | angler jargon used raw, explained only in あそびかた — same MK8DX rule (ミニターボ is never explained in the HUD) |
| Catch card | 釣りあげた！ アジ 26.4cm 群れで回る、夕餉の魚。 | catch shout + name + a one-line quip per fish — あつまれ どうぶつの森 |
| Result head | 本日の釣果 | 本日の + result noun — リングフィット アドベンチャー「本日の運動結果」 |
| Rank | 駆け出し→一人前→熟練→達人→名人 | craft-rank ladder — ファンタジーライフ, 釣り人 life ranks (駆け出し・一人前・熟練・達人) |
| Result misc | 点数／尾数／最大／最高点／ボウズ／ツ抜け／もう一度 | keep |

## REVIEW

**Verdict: FAIL.** The direction is right: type split by role across 3 families, print palette, no glow or CSS gradients, daisen + seal title layout, gyotaku result. It fails on three things: a grey CG-looking sky, fight feedback that can't be read, and telop/web-button styling. Fixes 1–6 are required to pass; 7–10 are strongly recommended.

Smallest text in the shots: 12px (時刻/釣果 labels, tension zone names, result stat labels). Readable at 1280×720 (desktop-fight) and at 390×844 (mobile-result).

1. **desktop-title / -waiting / -fight, mobile-title** → The mid-sky fade passes through neutral grey and leaves no paper showing. It reads as an overcast CG sky, not bero-ai printed on paper. → print-shader.js SKY_FRAG: set washS to asagi #8fb3c9 only (ai mix 0.38 → 0); paleWash weight 0.58 → 0.25. Target: deep band → clean asagi → paper #efe6d2 by mid-sky. Ref: Hiroshige's Fuji views with ichimonji-bokashi (Ashmolean blog; Ōta "Hiroshige Blue", notes §1).
2. **desktop-dusk** → At 17:50, with 時合 showing, the beni band is a thin pale-pink line, mostly hidden behind Fuji and the headlands. It reads as pastel haze. → SKY_FRAG: bandCenter 0.155 → 0.20; upward falloff 0.145 → 0.09; the dusk weight should reach 1.0 at uDusk 0.4 instead of rising linearly. Target: a 20–30px band, solid #b8322a at the core, ragged top edge fading into paper, at most 3% of the frame. Ref: JAANUS ichimonji-bokashi (拭き上げ, notes §2); 名所江戸百景「浅草田甫酉の町詣」.
3. **all play shots + desktop-title** → There is no horizon. The far water (y≈160–215) ends in a grey line, so the sea melts into the sky. → print-shader.js WATER_FRAG: horizon mix 0.78 → 1.0; lower edge smoothstep(0.875, 0.925) → (0.84, 0.88); farCol paper mix 0.22 → 0.12. Target: a solid 4–6px #1d3557 strip at 1280×720. Ref: RISD catalogue and Worcester "Travels with Hiroshige" (calm water: dark near shore, light offshore, dark again at the horizon; notes §7).
4. **desktop-fight (tension strip)** → The needle is 3px #1e1f26 on #2f5d8a (about 2.4:1), so it vanishes in the 適正 zone. "このまま" is 13px: the smallest text on screen, yet the only live instruction. → style.css #needle: width 3px → 5px, background #efe6d2, 1px #1e1f26 left and right borders (at least 4.8:1 on ai/beni, 7.4:1 on asagi). .fight-msg: 13px → 20px, weight 800, #1e1f26 (#b8322a only in the danger state). Ref: paper-reserve crest lines on bero-ai (notes §7); CEDEC2022 CC2 rule of checking at real resolution (de-AI notes §1).
5. **desktop-fight (掛かった！)** → Paper fill + 3px stroke + 5px beni drop shadow looks like a TV telop. The offset is 5× the print's own ~1px registration error. → style.css .cue: remove -webkit-text-stroke and text-shadow. Put the text on a paper slip #efe6d2 with the .cartouche double rule, padding 6px 22px, text #1e1f26. Size clamp(52px, 9vw, 110px) → clamp(44px, 7vw, 84px). Ref: the title daisen, i.e. Hiroshige's title cartouche (notes §7).
6. **desktop-title / -result, mobile-title / -result (buttons)** → 4px hard offsets in beni and ai make them look like neo-brutalist web buttons. → style.css .inkbtn: shadow 4px 4px 0 #b8322a → 2px 2px 0 #b8322a. .inkbtn.secondary: drop the #2f5d8a offset and use the cartouche double rule (inset 2px #efe6d2 + inset 3px #1e1f26). :active shadow → 0. Ref: kentō-zure ≈1px (notes §5, Alembic); double-ruled cartouche (notes §7).
7. **desktop-waiting / -fight / -dusk** → Two feathered dark smudges in the near water (x≈370–500 y≈395; x≈570–655 y≈500) are the only airbrushed edges in the frame. → main.js (not in pack): if they are fish shadows, make them flat #1d3557 at 0.5 opacity with a hard, noise-ragged edge and no blur. If they are decoration, delete them. Ref: Worcester (Hiroshige's water is flat block impressions + bokashi, notes §7).
8. **all play shots** → The ochre #c8a464 boat, rod and lantern cover about 4% of the frame at bottom-centre, a second warm hue competing with beni. → main.js boat/rod/lantern: createBokashiMaterial with pigment 'paper', dark 'asagi', plus the existing 1.7px sumi outline; stop using ochre. Ref: the aizuri-e impression of Hokusai 冨嶽三十六景「甲州石班沢」 (angler and rock printed in blues only; notes §1).
9. **mobile-title** → The pine is a floating scrap (x0–115 y70–118) plus a cut-off fragment (x0–65 y245–290). The boat is hidden under the menu, and y300–670 is empty water. → main.js portrait framing (aspect < 0.8): anchor the pine trunk on the left edge at scale ×1.6, so the branch enters from the top-left, takes at most 30% of the width, and stays clear of Fuji. Otherwise remove it. Pitch the camera so the boat bow and lantern sit at 58–78% of screen height (the menu top is at 80%). Ref: 名所江戸百景「八景坂鎧掛松」 (notes §7).
10. **desktop-result / mobile-result / desktop-fight / how screen (copy)** → "釣り人" is a job name, not a rank. The "釣果" seal repeats 本日の釣果 and adds a 5th beni spot. "このまま" reads as narration. "大物は時合に近づきます。" sounds translated. → main.js #rankLine: 見習い → 駆け出し; 釣り人 → 一人前 at the same threshold; higher tiers 熟練／達人／名人. index.html L82: remove .result-seal (the gyotaku keeps its 藍摺 seal). #fightMsg: このまま → その調子. index.html L60: →「時合には大物が寄ってきます。」 (anglers say 魚が寄る). Ref: ファンタジーライフ, 釣り人 ranks.