# Little Wonder

> Ten pixels tall, and most of that is starlight.
> Three-pixel capitals and four-pixel kana stand on one baseline,
> so GAME and ゲーム march across the same small grid,
> and the long vowel finally gets its bar: ー.
> Built for small screens, by small earthlings, at hours when the cats are asleep.

![A game-over screen: GAME OVER ゲームオーバー, SCORE スコア, 1UP プレイヤー, the alphabet, Spanish and German, and kana](specimen.png)

![A cat in a cargo crate under the stars: ニャーーーーー! MEOW, HELD AS LONG AS IT LIKES](specimens/nyaa.png)

![A radio's green screen: こちら スーパーキャット, CARGO: ネコ 99ひき, 99 CATS ABOARD, ALL ASLEEP. OVER~](specimens/radio.png)

![A crowned lizard in a speech bubble: ワーッハッハ! パーフェクトな プランだー! (PLAN NO. 47)](specimens/villain.png)

![Seven sleeping cats on a small planet, one small watcher, and ネ ネ ネコ ネーーコ! stuttering across the sky](specimens/beat.png)

![Before: ゲ ム and ス パ with gaps, every katakana word holding its breath. After: ゲーム スーパー](specimens/breath.png)

![A postcard from orbit: BON VOYAGE !, MON CŒUR RESTE À BORD, AVEC MA SŒUR., L'HAŸ-LES-ROSES, ÆTHER, ŒUVRE, BOA VIAGEM! SAUDAÇÕES DE SÃO PAULO, MÃE. AS NAVES ESTÃO PRONTAS.](specimens/postcard.png)

![A transmission in Polish and Turkish: ŁĄCZNOŚĆ!, ZAŻÓŁĆ GĘŚLĄ JAŹŃ. GWIAZDA DELFINA WZYWA: ŚPIESZCIE SIĘ, KOTY CZEKAJĄ!, İSTANBUL'DAN SELAM! KEDİLER IŞIK HIZINDA GİDİYOR. DOĞRU, ŞİMDİ!](specimens/transmission.png)

![Close-up of the glyphs added in 1.004: Ą Ć Ę Ł Ń Ś Ź Ż beside Ç Á Ä, ą ć ę ł ń ś ź ż, Ğ İ I Ş and ğ ı ş, ŁÓDŹ, IĞDIR, ŞİŞLİ](specimens/diacritics.png)

![Close-up of the glyphs added in 1.003: Ã Õ ã õ beside Ñ Ä Ö, Æ Œ æ œ Ÿ ÿ, SÃO JOÃO, CŒUR](specimens/accents.png)

![Close-up of the glyphs added in 1.002: ゎ ヮ ヵ ヶ, 『ゲーム』 〜 ・, ẞ ß « » „ ‚ – — ·, STRASSE STRAẞE](specimens/added.png)

**日本語:** Little Wonder は、ゲーム用の小さなピクセルフォントです。英字の大文字とひらがな・カタカナが、
同じ 10 ピクセルの枠、同じベースラインに並びます。長音符「ー」と濁音・半濁音のかな（ガ、パなど）も入っています。
ライセンスは SIL Open Font License 1.1 です。

## What's included

484 characters on one grid, for games in English, Spanish, German, French,
Brazilian Portuguese, Italian, Polish, Turkish, Russian, Ukrainian and Japanese:

- **Latin capitals**, 3 pixels wide and 5 tall: A–Z, digits, ASCII punctuation,
  Á É Í Ó Ú Ñ Ü ¿ ¡, Ä Ö, À Â Ç È Ê Ë Ì Î Ï Ò Ô Ù Û, Ã Õ, Æ Œ Ÿ,
  Ą Ć Ę Ł Ń Ś Ź Ż, Ğ İ Ş, ª º ° ´ € £ … and typographic quotes. Lowercase is
  drawn as capitals.
- **Cyrillic capitals** for Russian and Ukrainian, on the same grid and mostly
  3 pixels wide: А–Я, Ё Є І Ї. Д И Й Л Ц Ъ are 4 pixels wide, Ж Ш Ы Ю 5, like
  M and W, and Щ 6; every one stays within the capitals' 5 rows. А В Е К М Н О Р С Т Х І Ё are the Latin letters' glyphs. Lowercase is
  drawn as capitals. Ukrainian's Ґ isn't drawn yet.
- **Hiragana and katakana**, 4 pixels wide and 5 tall, with the small kana
  (ぁぃぅぇぉ ァィゥェォ っゃゅょ ッャュョ), ゛ ゜ 、。「」【】 ¥ and a set of
  game symbols (● ○ ★ ♥ ♪ ◆ ■ □ ◀ ▶ …).
- **ー**, the long-vowel mark, which most katakana words need (ゲーム, スコア, プレイヤー).
- **Everything English, Spanish, German, French, Brazilian Portuguese, Italian,
  Polish, Turkish, Russian, Ukrainian and Japanese text needs**, kanji and Ґ aside:
  [charsets/en-es-de-fr-pt-it-pl-tr-ru-uk-ja.txt](charsets/en-es-de-fr-pt-it-pl-tr-ru-uk-ja.txt),
  which the build checks (« » „ ‚ – — · ß ẞ Ã Õ Æ Œ Ÿ Ą Ł Ż Ğ İ ı Ş Ё Є Ї Ъ ゎ ヮ ヵ ヶ 『』 ・ 〜
  among them; ß, æ, œ, ÿ and the Polish, Turkish and Cyrillic lowercase are drawn as
  capitals).
- **Spaces**: the space and the no-break space are 2 pixels wide, and the narrow
  no-break space (U+202F, French's before : ; ! ? and inside « ») is 1 pixel.
- **Full-width ASCII forms** (！？＆（）０–９Ａ–Ｚ and the rest of U+FF01–U+FF5E)
  draw as their ASCII characters, at the same half width.
- **Voiced kana**, precomposed: が–ぽ, ガ–ポ, ゔ, ヴ, ヷ, ヺ, so text typed the usual
  way (ゲ, not ケ゛) just works.

The kana characters come from [NegaPico](https://github.com/hicchicc/NegaPico) and
[x5y8pxNegaTape](https://github.com/hicchicc/x5y8pxNegaTape) (SIL OFL 1.1); see OFL.txt.

## Metrics

| | Font units | Pixels |
| --- | --- | --- |
| Units per em | 1000 | 10 (one pixel = 100 units) |
| Ascent / descent / line gap (hhea and OS/2 typo) | 700 / 200 / 30 | 7 / 2 / 0.3 |
| Capitals, digits and kana | 0 to 500 | 5 rows on the baseline |
| Accents and umlauts | 600 to 800 | the 7th and 8th pixel rows above the baseline |
| Descenders | down to -200 | 2 rows |
| Advances | Latin mostly 400; kana and ー 500; voiced kana 1000 | 4; 5; 10 |

Every outline point and every advance is a whole number of pixels.

## Using it as a pixel font

- Draw it at **10 px or a multiple of it** (20, 30, 40…). At 10 px one font pixel
  is one screen pixel.
- Turn **antialiasing and hinting off**, and use **nearest filtering** when the
  text is drawn into a texture that gets scaled.
- Put text at **whole-pixel positions**.

In Godot, import the TTF with Antialiasing *None*, Hinting *None* and Subpixel
Positioning *Disabled*. In a browser:

```css
@font-face { font-family: "Little Wonder"; src: url(LittleWonder.woff2) format("woff2"); }
.pixel { font: 20px/20px "Little Wonder"; -webkit-font-smoothing: none; font-smooth: never; }
```

Notes:

- Voiced kana are two cells wide: the base kana, then ゛ or ゜ in the next 5-pixel
  cell. Text should be in composed form (NFC); the combining ゙ (U+3099) isn't in
  the font.
- Turkish: since lowercase is drawn as capitals, i is drawn as I and ı (dotless)
  as I too, but Turkish capitalises i as İ. A game showing Turkish text should
  draw its i as İ (U+0130), as an uppercase conversion with the Turkish locale does.
- A few symbols sit on emoji code points (🐱 😐 🅾 ❎ ⬆ ⬇ ⬅ ➡). If Little Wonder
  comes first in a font stack, it draws those emoji as pixel symbols.

## Files

| File | What |
| --- | --- |
| `fonts/LittleWonder.ttf`, `fonts/LittleWonder.woff2` | The font |
| `fonts/LittleWonder.bdf` | The same glyphs as a 10-pixel bitmap font |
| `fonts/LittleWonder-chart.png` | Every glyph, at 4× |
| `src/*.txt` | Every glyph as rows of `#` and `.` |

To rebuild:

```sh
python3 -m venv .venv && .venv/bin/pip install fonttools brotli pillow freetype-py
.venv/bin/python build.py            # fonts/, checked by rendering every glyph from the TTF
.venv/bin/python specimens/make.py   # specimen.png and specimens/, rendered from the TTF
```

## License

Little Wonder is licensed under the [SIL Open Font License, Version 1.1](OFL.txt)
(FAQ: <https://openfontlicense.org>). You can use it in games and other software,
commercial or not, embed it, modify it and redistribute it; you can't sell the
font on its own. When you ship it, include `OFL.txt`, or put a credit like this
on your game's page:

```
Font: Little Wonder (https://github.com/explodi/little-wonder)
Copyright 2026 The x5y8pxNegaTape Project Authors (https://github.com/hicchicc/x5y8pxNegaTape)
Copyright 2026 The NegaPico Project Authors (https://github.com/hicchicc/NegaPico)
Copyright 2026 explodi (https://github.com/explodi/little-wonder)

This Font Software is licensed under the SIL Open Font License, Version 1.1.
This license is available with a FAQ at: https://openfontlicense.org
```

The build scripts are offered under the same license.
