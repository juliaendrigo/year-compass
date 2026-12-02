<p align="center"><img src="docs/banner.svg" alt="YearCompass" width="100%"></p>

<p align="center">The booklet that helps close your year and plan the next one, in the terminal.<br>In English and Catalan. All credit for the booklet goes to <a href="https://yearcompass.com">YearCompass</a>.</p>

```sh
yc
```

Read, think, type. It saves by itself, and your answers never leave your computer.

## Commands

| Command | What it does |
|---|---|
| `yc` | open the latest year |
| `yc 2025` | open the one that closes 2025 |
| `yc archive` | pick a year from a list |
| `yc export` | save a year to Downloads, as Markdown, plain text, a web page or JSON |
| `yc language` | English or Catalan (or straight there: `yc cat`, `yc eng`) |
| `yc welcome` | play the opening again |
| `yc where` | where your answers are kept |
| `yc help` | all of this |

`yc export` asks for whatever you leave out, and the order doesn't matter: `yc export 2025 html`.
Give it a file name to choose where it goes: `yc export 2025 compass.html`. For a PDF, print the web page.

## Keys

| Key | What it does |
|---|---|
| `tab` `⇧tab` | next and previous box, on into the next page |
| scroll | turn the page |
| `↑` `↓` `⏎` | move and open, in the overview |
| `a` | the archive, from the overview |
| `e` | export, from the archive |
| `esc` | back to the overview |
| `ctrl+c` | quit, from anywhere |

To select text with the mouse, hold `⇧` and drag.

## Years

- A new one opens every 1 December: 2026 « | » 2027 on 1 December 2026.
- It becomes read-only when its new year is over: 2025 « | » 2026 on 1 January 2027.

## Install

It needs Python 3.9 or later and nothing else. On a Mac, the one that comes with Apple’s developer tools is enough
(`xcode-select --install`).

It hasn’t been tested on Linux yet but should work.

```sh
git clone https://github.com/juliaendrigo/year_compass.git
mkdir -p ~/.local/bin
ln -s "$PWD/year_compass/compass.py" ~/.local/bin/yc
```

If `yc` isn't found, add `~/.local/bin` to your `PATH`.

<details>
<summary><b>Where things are</b></summary>

- **Answers:** `~/.local/share/compass/<year>.json`, readable only by you. `backups/` has one copy of each year, from
  before the last day you wrote in it.
- **Questions:** `PAGES` in `compass.py`, and their Catalan in `catalan.py`. Keep the ids: answers are stored under them.

</details>

## Credits

**[YearCompass](https://yearcompass.com)** made the booklet: the questions, the words, the name and the logo are theirs.
It's free, in many languages, and made with love by an international team in Budapest, Hungary. If you like this, get the
original and [share it with your friends](https://yearcompass.com).

This is a personal version for the terminal, not an official one. The text is from the English and Catalan booklets, with
a few lines changed to suit a terminal and the Catalan lightly edited.

Like the booklet, all of it is licensed [CC BY-NC-SA 4.0](LICENSE): credit YearCompass, nothing commercial, and share under
the same licence.
