# 検証ブリーフ: <title> / <EN TITLE>

<2–4 sentences: what the game is, the session length, the art style, the language of the UI.>

## 要件
<!-- One observable requirement per line. Each line must name WHAT a screenshot / DOM / input / playtest can show. -->
- R01 タイトル画面に <logo>、<buttons> があり、背後に3Dの<scene>が見える。
- R02 <input> で <action>（タッチは <touch input>）。
- R03 <core mechanic visible cue>
- ...
- R1x デスクトップの実キー入力とモバイルの実タッチ入力で、タイトル→<first play state>へ進む。
- R1x 1280x720と390x844の両方で、見える文字が画面外や重なりにならない。
- R1x ブラウザコンソールに error / uncaught exception がない。
- R1x プレイ中120フレームで draw calls < <N>、triangles < <M>。SwiftShader時間は相対値として記録する。
