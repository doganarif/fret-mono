# Fret Mono

A coding font that shows hidden characters.

<img src="art/reveal.png" width="640" alt="A line in AGENTS.md with a smuggled instruction, a zero-width space and look-alike letters, all visible in Fret Mono">

Text can carry characters that you cannot see but a compiler or a coding agent still reads. Fret Mono
draws them:

- **Smuggled text** written in invisible Unicode tags is spelled out, letter by letter.
- **Zero-width characters** and **direction overrides** appear as badges.
- **Look-alike letters**, such as a Cyrillic `а` inside a Latin word, are underlined. Normal Cyrillic text is
  not, but a lone word made only of look-alikes, such as `сор`, is.

It needs no plugin and keeps working when ligatures are turned off.

## Install

Download the latest [release](https://github.com/doganarif/fret-mono/releases/latest) and install the
`.ttf` files. There are two families, each in Regular, Bold, Italic and Bold Italic:

| Family | Use it when |
| --- | --- |
| Fret Mono | You want the font alone, or your terminal draws its own icons |
| Fret Mono NF | You need [Nerd Fonts](https://www.nerdfonts.com) icons in the font |

The font is drawn on a pixel grid for 16px, so 16px and 32px look best.

## Where it works

An app has to hand the hidden character to the font. Not every app does.

| App | Hidden characters | Look-alikes |
| --- | --- | --- |
| Chrome | Yes | Yes |
| Safari | Yes, but spaces and punctuation in smuggled text are dropped | Yes |
| Zed | Yes, some are replaced by Zed's own marks | Yes |
| Alacritty | A frame around the cell, the text is not spelled out | No |

Fret Mono helps you notice something odd while reading. It does not replace a scanner.

## What is inside

<img src="art/specimen.png" width="640" alt="Latin and Cyrillic letters, digits, code symbols and box drawing in Fret Mono">

Latin for most European languages, Russian, Ukrainian and Belarusian Cyrillic, box drawing, blocks,
braille, Powerline separators and arrows. There are no ligatures.

## Build

Every glyph is drawn by Python code in [`sources`](sources). There is no font editor file.

```sh
uv run sources/build.py
uv run pytest
```

## License

The font and its sources are under the [SIL Open Font License 1.1](OFL.txt). Use it anywhere, including
commercial work. You may change and share it under the same license, but not sell it by itself.

The icons in Fret Mono NF come from Nerd Fonts and keep the licenses of their projects, collected in
[`sources/icons/licenses`](sources/icons/licenses).
