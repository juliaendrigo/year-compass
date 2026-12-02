#!/usr/bin/env python3
"""YearCompass: the booklet that helps close your year and plan the next one.

  yc             open the latest year
  yc 2025        open the one that closes 2025
  yc archive     pick a year from a list
  yc export      save a year to Downloads
  yc language    change the language
  yc welcome     play the opening again
  yc where       see where your answers are
  yc help        show this

  Export as md, txt, html or json: yc export 2025 html
  It saves as you type, and nothing leaves your computer.
"""
# To change the questions, edit PAGES below. Keep the ids (the short first words): answers are stored under them.
import curses, html, json, math, os, random, re, shutil, signal, subprocess, sys, tempfile, termios, time, tty, unicodedata
from datetime import date
import catalan
from lettering import NAME, big

DIR = os.path.expanduser(os.environ.get("COMPASS_DIR") or "~/.local/share/compass")
MIN_W, MIN_H = 44, 12

LANGUAGES = {"en": "English", "ca": "Català"}
CALLED = {"en": "en", "eng": "en", "english": "en", "ca": "ca", "cat": "ca", "catalan": "ca", "català": "ca"}   # yc cat
WORDS = {}                                                # the translation, if it's not in English: see speak()
def tr(text, *bits):
    """The text in your language, its {}s filled in."""
    text = WORDS.get(text, text); return text.format(*bits) if bits else text

# The words are the YearCompass booklet's own (yearcompass.com, en-GB), licensed CC BY-NC-SA 4.0, with a few changed
# to suit a terminal.
AREAS = [("family", "Personal life, family"), ("work", "Career, studies"), ("friends", "Friends, community"),
         ("fun", "Relaxation, hobbies, creativity"), ("body", "Physical health, fitness"),
         ("mind", "Mental health, self-knowledge"), ("habits", "Habits that define you"),
         ("world", "A better tomorrow*")]

# (part, [(id, title, a line about it, [(id, prompt)])])   {old} and {new} would become the years
PAGES = [
    ("The past year", [
        ("calendar", "Going through your calendar", "",
         [("all", "Go through last year’s calendar week by week. If you see an important event, family gathering, "
                  "friendly get-together or a significant project, write it down here.")]),
        ("areas", "This is what my last year was about",
         "We live our lives through distinct but interconnected aspects. Take a look at the areas below and ask yourself "
         "what the significant events in each of them were. Write down your answers.",
         AREAS),
        ("sentences", "Six sentences about my past year", "",
         [("wise", "The wisest decision I made..."), ("lesson", "The biggest lesson I learned..."),
          ("risk", "The biggest risk I took..."), ("surprise", "The biggest surprise of the year..."),
          ("others", "The most important thing I did for others..."), ("finished", "The biggest thing I completed...")]),
        ("questions", "Six questions about my past year", "",
         [("proud", "What are you most proud of?"),
          ("shaped_me", "Who are the three people who influenced you the most?"),
          ("shaped", "Who are the three people you influenced the most?"),
          ("undone", "What were you not able to accomplish?"),
          ("self", "What is the best thing you have discovered about yourself?"),
          ("thanks", "What are you most grateful for?")]),
        ("moments", "The best moments", "",
         [("all", "Describe the greatest and most memorable, joyful moments from last year. Write them down here. How did "
                  "you feel? Who was there with you? What were you doing? What kind of smells, sounds or tastes do you "
                  "remember?")]),
        ("wins", "Three of my biggest accomplishments", "",
         [("list", "List your three greatest accomplishments from last year here."),
          ("how", "What did you do to achieve these?"), ("who", "Who helped you achieve these successes? How?")]),
        ("hard", "Three of my biggest challenges", "",
         [("list", "List your three biggest challenges from last year here."),
          ("who", "Who or what helped you overcome these challenges?"),
          ("learned", "What have you learned about yourself by overcoming these challenges?")]),
        ("forgive", "Forgiveness", "",
         [("all", "Did anything happen during the past year that still needs to be forgiven? Deeds or words that made you "
                  "feel bad? Or are you angry with yourself? Write it down here. Do yourself good by forgiving.*")]),
        ("letgo", "Letting go", "",
         [("all", "Is there anything else you need to say? Is there anything you have to let go of before you can start your "
                  "next year? Write it down, then think about it and let it all go.")]),
        ("words", "The past year in three words", "", [("all", "Choose three words to define your past year."), ("two", ""), ("three", "")]),
        ("book", "The book of my past year", "",
         [("all", "A book or a movie was made about your past year. What title would you give it?")]),
        ("goodbye", "Goodbye to your last year", "",
         [("all", "If there is anything else left that you would like to write down, or there is anybody you would like to "
                  "say goodbye to, do it now.")]),
    ]),
    ("The year ahead", [
        ("dream", "Dare to dream big", "",
         [("all", "What does the year ahead of you look like? Why will it be great? What would happen in an ideal world? "
                  "Write, let go of your expectations and dare to dream.")]),
        ("areas_new", "This is what my next year will be about",
         "Take a look at the areas of your life and decide your goals for each of them for the next year. Put those goals on "
         "the page—this is the first step towards realizing them.",
         AREAS),
        ("triplets", "Magical triplets for the year ahead", "",
         [("love", "I will love these three things about myself."), ("drop", "I am ready to let go of these three things."),
          ("achieve", "I want to achieve these three things the most."),
          ("pillars", "These three people will be my pillars during rough times."),
          ("discover", "I will dare to discover these three things."),
          ("no", "I will have the power to say no to these three things."),
          ("home", "I will make my surroundings cozy with these three things."),
          ("morning", "I will do these three things every morning."),
          ("treat", "I will pamper myself with these three things regularly."), ("places", "I will visit these three places."),
          ("close", "I will connect with my loved ones in these three ways."),
          ("rewards", "I will reward my successes with these three presents.")]),
        ("sentences_new", "Six sentences about my next year", "",
         [("stop", "This year I will not procrastinate any more over..."),
          ("energy", "This year I will draw the most energy from..."), ("brave", "This year, I will be bravest when..."),
          ("yes", "This year I will say yes when..."), ("advice", "This year I advise myself to..."),
          ("special", "This year will be special for me because...")]),
        ("word", "My word for the year ahead", "",
         [("all", "Pick a word to symbolise and define the year ahead. You can look at this word if you need some extra "
                  "energy, so you remember not to give up your dreams.")]),
        ("wish", "Secret wish", "", [("all", "Unleash your mind. What is your secret wish for the next year?")]),
        ("sign", "Signature", "I believe anything is possible this year.", [("name", "signature")]),
    ]),
]
NOTES = {"areas": "* What did you do this year to leave the world in a better shape than you found it?",
         "areas_new": "* What will you do next year to leave the world in a better shape than you found it?",
         "forgive": "* If you don’t feel ready to forgive yet, jot it down anyway. It can work wonders."}   # at the foot of the page
AFTER = {"goodbye": ["You’re done with the past year.", "You have just finished the first part.", "Take a deep breath.",
                     "", "Get some rest."],
         "wish": ["Congratulations, you’ve just planned your year!"]}   # under a section's box, if there's room
CREDITS = [["Made with love by an international team in Budapest, Hungary.", "https://yearcompass.com/gb"],
           ["Do you like YearCompass? Share it with your friends! Help us help as many people as possible."],
           ["Should you discover any typos, grammatical mistakes, or any other problems,",
            "be kind and drop us a line at the website above."],
           ["This work is licensed under a Creative Commons",
            "Attribution-NonCommercial-ShareAlike 4.0 International license."], ["(cc) BY NC SA"]]   # under the signature
SECTIONS = [sec for _, secs in PAGES for sec in secs]
# every prompt, in order: (the id its answer is stored under, its section's number, its number in it, the prompt)
ASKS = [(f"{sec[0]}.{i}", n, k, ask) for n, sec in enumerate(SECTIONS) for k, (i, ask) in enumerate(sec[3])]
IDS = [a[0] for a in ASKS]
JOINED = {"hard", "book", "goodbye", "wish"}              # on the same page as the section before, as in the booklet
ACROSS = {"areas": 2, "areas_new": 2, "words": 3}         # boxes side by side; the others are bars, one under another
LINES = {"words": 1, "book": 1, "word": 2}                # boxes this many lines tall; the others share the rest of the page
LISTS = {"triplets", "words"}                             # exported as lists
SIGN, SIGNED = "sign.name", "sign.date"                    # the signature, and the day it was signed
PART = [p for p, (_, secs) in enumerate(PAGES) for _ in secs]   # which part each section is in
SHEETS = []                                               # the pages: each is a run of prompts (numbers in ASKS)
for _i, (_, _n, _k, _) in enumerate(ASKS):                # a section each, but two for the triplets, and some share one
    if _k == 0 and SECTIONS[_n][0] not in JOINED or _k == 6 and SECTIONS[_n][0] == "triplets": SHEETS.append([])
    SHEETS[-1].append(_i)
SHEET_OF = [n for n, asks in enumerate(SHEETS) for _ in asks]   # the page each prompt is on
OVERVIEW_NO, PART_NO, SHEET_NO = 4, [], []                # page numbers: the cover is 1, welcome 2, get ready 3, then these
_no = OVERVIEW_NO
for _asks in SHEETS:
    if PART[ASKS[_asks[0]][1]] == len(PART_NO): _no += 1; PART_NO.append(_no)   # the page that opens the part
    _no += 1; SHEET_NO.append(_no)
WHEEL_UP, WHEEL_DOWN = "wheel-up", "wheel-down"           # what key() calls them
SLIDE, QUIET = 0.35, 0.15                                 # seconds a page takes to slide in; and of no scrolling before the next can
def ids(sec): return [f"{sec[0]}.{i}" for i, _ in sec[3]]


# ── storage ───────────────────────────────────────────────────────────
class Damaged(Exception):
    """The file exists but can't be read. compass never writes over it."""

def path(year): return os.path.join(DIR, f"{year}.json")

def load(year):
    """The answers of the compass that closes `year`: {id: text}."""
    try:
        with open(path(year), encoding="utf-8") as f: data = json.load(f)
    except FileNotFoundError: return {}
    except (json.JSONDecodeError, UnicodeDecodeError) as e: raise Damaged(str(e))
    answers = data.get("answers") if isinstance(data, dict) else None
    if not isinstance(answers, dict) or not all(isinstance(v, str) for v in answers.values()):
        raise Damaged("it isn't a compass")
    return answers

def write_json(where, data):
    """Private to you, and swapped in whole, so it's never half-written."""
    os.makedirs(DIR, mode=0o700, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=DIR, prefix=".saving.")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f: json.dump(data, f, ensure_ascii=False, indent=1)
        os.replace(tmp, where)
    except BaseException:
        if os.path.exists(tmp): os.remove(tmp)
        raise

def load_config():
    """{"welcomed": you've seen the opening, "language": "en" or "ca"}"""
    try:
        with open(os.path.join(DIR, "config.json"), encoding="utf-8") as f: cfg = json.load(f)
    except (OSError, ValueError): return {}
    return cfg if isinstance(cfg, dict) else {}

def save_config(**new):
    try: write_json(os.path.join(DIR, "config.json"), {**load_config(), **new})
    except OSError: pass                                  # it'll play the opening again next time

def save(year, changed):
    """Write just the answers changed here over what's on disk, so two open windows don't undo each other.
    The day's first save keeps a copy of the file as it was: one a year, in place of the last."""
    answers = {**load(year), **changed}
    os.makedirs(DIR, mode=0o700, exist_ok=True)
    if os.path.exists(path(year)):
        backups = os.path.join(DIR, "backups"); os.makedirs(backups, mode=0o700, exist_ok=True)
        copy = os.path.join(backups, f"{year}.json")
        if not os.path.exists(copy) or date.fromtimestamp(os.path.getmtime(copy)) != date.today(): shutil.copy(path(year), copy)
    write_json(path(year), {"closes": year, "answers": answers})
    return answers

def default_year(today=None):
    """The latest one there is: 2026 « | » 2027 opens on 1 December 2026."""
    today = today or date.today()
    return today.year if today.month == 12 else today.year - 1

def fill(text, year): return text.replace("{old}", str(year)).replace("{new}", str(year + 1))

def script(name):
    """A name in handwriting: 𝓛𝓲𝓴𝓮 𝓽𝓱𝓲𝓼. Letters with accents stay as they are."""
    return "".join(chr(0x1D4D0 + ord(ch) - 65) if "A" <= ch <= "Z" else chr(0x1D4EA + ord(ch) - 97) if "a" <= ch <= "z"
                   else ch for ch in name)

def signed_on(answers):
    """'2 December 2026', or nothing if it isn't signed."""
    try: d = date.fromisoformat(answers.get(SIGNED, ""))
    except ValueError: return ""
    months = catalan.MONTHS if WORDS else "January February March April May June July August September October November December".split()
    return f"{d.day} {months[d.month - 1]} {'de ' if WORDS else ''}{d.year}" if answers.get(SIGN, "").strip() else ""

def archive():
    """The years you've opened, the latest first."""
    try: names = os.listdir(DIR)
    except OSError: return []
    years = (int(n[:4]) for n in names if re.fullmatch(r"[0-9]{4}\.json", n))
    return sorted((y for y in years if y <= default_year()), reverse=True)

def is_old(year, today=None):
    """To read, not to change: 2025 « | » 2026 is old from 1 January 2027."""
    return (today or date.today()).year > year + 1

def year_rows(years): return [(f"{y} « | » {y + 1}" + f"  {tr('[read-only]')}" * is_old(y), about(y)) for y in years]

def about(year):
    """How far a year is, for the archive."""
    try: answers = load(year)
    except (OSError, Damaged): return tr("can’t be read")
    n = sum(all(answers.get(i, "").strip() for i in ids(sec)) for sec in SECTIONS)
    return tr("signed {}", signed_on(answers)) if signed_on(answers) else f"{n}/{len(SECTIONS)}"

def written(year, answers):
    """What you wrote, in order: (part, section, question, its lines, whether they're a list)."""
    for part, secs in PAGES:
        for sec in secs:
            bullets, asks = sec[0] in LISTS, [(i, ask, answers.get(i, "").strip()) for i, (_, ask) in zip(ids(sec), sec[3])]
            if sec[0] == "words": asks = [(asks[0][0], asks[0][1], "\n".join(text for _, _, text in asks).strip())]   # one list of three
            for i, ask, text in asks:
                if not text: continue
                if i == SIGN: ask, text = sec[2], ", ".join(filter(None, (text, signed_on(answers))))
                lines = [l.strip() for l in text.split("\n") if l.strip()] if bullets else text.split("\n")
                yield fill(part, year), fill(sec[1], year), fill(ask, year), lines, bullets

def grouped(year, answers):
    """The same, as a run of ("part" or "section" or "ask", text) and ("list" or "text", lines)."""
    was = None, None
    for part, sec, ask, lines, bullets in written(year, answers):
        if part != was[0]: yield "part", part
        if (part, sec) != was: yield "section", sec
        was = part, sec
        yield "ask", ask
        yield "list" if bullets else "text", lines

def markdown(year, answers):
    draw = {"part": "## {}".format, "section": "### {}".format, "ask": "**{}**".format,
            "list": lambda x: "\n".join(f"- {l}" for l in x), "text": "  \n".join}   # two spaces: a new line in markdown
    return "\n\n".join([f"# YearCompass {year} « | » {year + 1}"] + [draw[kind](x) for kind, x in grouped(year, answers)]) + "\n"

def plain(year, answers):
    """Text to read, 76 wide."""
    width = 76
    def rows(text, first="", rest=""):
        return [(rest if a else first) + text[a:b].rstrip() for a, b in wrap(text, width - len(first))]
    out = [f"YearCompass  {year} « | » {year + 1}"]
    for kind, x in grouped(year, answers):
        if kind == "part": out += ["", "", x, "━" * width]
        elif kind == "section": out += ["", x]
        elif kind == "ask": out += [""] + rows(x)
        else:
            mark = "  • " if kind == "list" else "  "
            for line in x: out += rows(line, mark, " " * len(mark))
    return "\n".join(out) + "\n"

def web(year, answers):
    """A page to read, or to print (and so to save as a PDF)."""
    tags = {"part": "h2", "section": "h3", "ask": "h4"}; out = []
    for kind, x in grouped(year, answers):
        if kind in tags: out.append(f"<{tags[kind]}>{html.escape(x)}</{tags[kind]}>")
        elif kind == "list": out.append("<ul>" + "".join(f"<li>{html.escape(l)}</li>" for l in x) + "</ul>")
        else: out.append("<p>" + "<br>".join(map(html.escape, x)) + "</p>")
    return f"""<!doctype html>
<html lang="{"ca" if WORDS else "en"}"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>YearCompass {year} « | » {year + 1}</title>
<style>
body {{ font: 17px/1.55 Baskerville, "Libre Baskerville", Georgia, serif; color: #111; background: #fff;
       max-width: 36em; margin: 4em auto; padding: 0 1.5em; overflow-wrap: break-word }}
h1 {{ text-align: center; font-size: 2.4em; line-height: 1.2; margin-bottom: 2em }} h1 small {{ display: block; font-size: .5em; color: #777 }}
h2 {{ text-align: center; border-bottom: 2px solid; margin-top: 3em }} h3 {{ margin: 2em 0 0; font-size: 1.25em }}
h4 {{ font-weight: normal; color: #666; margin: 1em 0 .2em }} p, ul {{ margin: 0 }}
h2, h3, h4 {{ break-after: avoid }}
@media print {{ body {{ margin: 0 auto }} h2 {{ break-before: page; margin-top: 0 }} }}
</style>
<h1>YearCompass <small>{year} « | » {year + 1}</small></h1>
{chr(10).join(out)}
</html>
"""

def data(year, answers):
    return json.dumps({"closes": year, "opens": year + 1, "signed": answers.get(SIGNED) or None,
                       "answers": [{"part": p, "section": s, "question": q, "answer": "\n".join(lines)}
                                   for p, s, q, lines, _ in written(year, answers)]}, ensure_ascii=False, indent=2) + "\n"

FORMATS = {"md": ("Markdown", "for notes apps", markdown), "txt": ("Plain text", "opens anywhere", plain),
           "html": ("Web page", "to read, print or save as a PDF", web), "json": ("JSON", "for other programs", data)}

def export(year, answers, where):
    """Write it to a file, in the format its name ends with. Never over one that's there."""
    text = FORMATS[where.rsplit(".", 1)[1].lower()][2](year, answers)
    with open(where, "x", encoding="utf-8") as f: f.write(text)

def downloads(year, kind):
    """A free name for it in Downloads (or your home folder)."""
    home = os.path.expanduser("~"); folder = os.path.join(home, "Downloads"); n = 1
    if not os.path.isdir(folder): folder = home
    while True:
        where = os.path.join(folder, f"YearCompass {year}{f' ({n})' if n > 1 else ''}.{kind}"); n += 1
        if not os.path.lexists(where): return where


# ── text ──────────────────────────────────────────────────────────────
def cw(ch):
    """How many columns a character takes."""
    if unicodedata.combining(ch) or ch in "‍️": return 0
    return 2 if unicodedata.east_asian_width(ch) in "WF" else 1

def dw(text): return sum(map(cw, text))

def clip(text, width):
    if dw(text) <= width: return text
    out = ""
    for ch in text:
        if dw(out + ch) > width - 1: break
        out += ch
    return out + "…"

def wrap(text, width):
    """The rows `text` fills at this width, as (start, end) positions. Every position of the cursor is on one row."""
    rows, at = [], 0
    for line in text.split("\n"):
        start, i, used, space, stop = at, at, 0, None, at + len(line)
        while i < stop:
            c = cw(text[i])
            while used + c > width and text[i] != " " and i > start:   # a space may hang off the end
                cut = space if space is not None else i
                rows.append((start, cut)); start, space = cut, None
                used = dw(text[start:i])
            used += c; i += 1
            if text[i - 1] == " ": space = i
        rows.append((start, stop)); at = stop + 1
    return rows

def row_of(rows, pos):
    """The row the cursor is on (where a long line wraps, the start of the next row)."""
    return max(r for r, (start, _) in enumerate(rows) if start <= pos)

def at_col(text, row, col, last):
    """The position in a row nearest to a column. `last`: the row ends its line, so the cursor can sit after it."""
    start, end = row; used = 0
    for i in range(start, end):
        if used + cw(text[i]) > col: return i
        used += cw(text[i])
    return end if last else max(start, end - 1)

def word_left(text, pos):
    while pos and text[pos - 1].isspace(): pos -= 1
    while pos and not text[pos - 1].isspace(): pos -= 1
    return pos

def word_right(text, pos):
    while pos < len(text) and text[pos].isspace(): pos += 1
    while pos < len(text) and not text[pos].isspace(): pos += 1
    return pos


# ── the intro ─────────────────────────────────────────────────────────
# the welcome page: (heading, its paragraphs)
WELCOME = [
    ("What is this?",
     ["It’s a YearCompass—your very own YearCompass, to be exact.",
      "It is the YearCompass booklet, made for the terminal. It helps you reflect on the past year and plan the next one. "
      "With a set of carefully selected questions and exercises, YearCompass helps you uncover your patterns and design a great year for yourself.",
      "The booklet has two distinct parts. The first half will help you review, learn from, and celebrate the year you’re "
      "leaving behind. The second half, on the other hand, is all about the future. You’ll be dreaming, planning, and "
      "preparing to get the most out of the new year."]),
    ("What do I need to fill out the booklet?",
     ["This terminal, your keyboard, a few hours of uninterrupted focus, and an open and honest mind. It saves as you "
      "type, so you can quit and come back whenever you like."]),
    ("Can I do this in a group?",
     ["Sure you can! Grab your friends and their laptops, and find a comfortable space. Everyone should fill "
      "out their own YearCompass, in their own terminal, but you can take breaks to discuss the exercises and share your "
      "thoughts and feelings.",
      "If you do this, please be mindful of your companions’ boundaries. Everyone should only share things they are "
      "comfortable with."]),
]
READY = ["Arrive.", "Prepare your tools and the space around you.", "Close your eyes and take five deep breaths.",
         "Let go of your expectations.", "Start when you feel ready."]
BREATHS, BREATH = 2, 6                                    # which of those counts five breaths, and the seconds for each
BIG_LOGO = """\
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣀⣀⣴⣤⡄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠒⠈⠥⣂⣿⣛⣉⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⡠⠐⠉⠀⣀⡤⢜⢿⣿⣿⣿⣿⣯⣭⣟⣲⡦⣄⡒⠴⣂⢀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠔⡡⠎⢐⣽⠶⠏⠡⡒⢙⡯⠟⠛⠛⠛⠛⠛⠿⢿⣿⣶⣝⣶⣌⠻⣿⣄⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⢀⠊⢈⣴⣿⣿⢗⡤⠗⠈⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠙⢿⣿⣯⣷⣞⣿⣷⡀⠀⠀⠀
⠀⠀⢀⡞⡀⠕⣱⣿⣿⣟⡷⠋⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⣿⣿⣿⣿⣿⣿⡄⠀⠀
⠀⠀⣼⣿⡹⣼⣾⣿⢻⡞⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⡘⣿⣿⣿⣿⣿⣿⡀⠀
⠀⢰⣿⣧⣿⣿⣿⠏⡜⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠰⠸⣿⣿⣿⣿⣿⣧⠀
⠀⣿⣿⣿⣿⣿⣿⡀⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢇⣿⣿⣿⣿⣿⣿⠀
⠀⣿⣿⣿⣿⣿⣿⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢠⣽⣿⣿⣿⣿⣿⡄
⢸⣿⣿⣿⣿⣿⣿⣇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠘⣿⣿⣿⣿⣿⣿⡇
⢸⢿⣿⣿⣽⣿⣿⣏⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⡄⣿⣿⣿⣿⣿⣿⠁
⠀⣿⣿⣿⣿⣿⡿⣿⣦⠄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠠⣸⣿⣿⣿⣿⣿⡟⠀
⠀⠘⣿⣿⣿⣿⣿⣔⠵⢝⡄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⣱⣿⣿⣿⣿⣿⣿⠇⠀
⠀⠀⠘⢿⣿⣿⣿⣿⣧⣄⡘⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⢔⣾⣿⣿⣿⣿⣿⣿⠏⠀⠀
⠀⠀⠀⠈⠻⣿⣿⣿⣿⣿⣿⣾⣶⣶⣤⣄⡀⠀⠀⠀⠀⠀⠀⠀⢀⢠⣷⣽⣿⣿⣿⣿⣻⣿⠏⠀⠀⠀
⠀⠀⠀⠀⠀⠈⠻⣿⣿⣿⣿⣿⣿⣿⣿⣿⣷⡄⠀⠀⠀⠀⢀⢴⡫⣷⣽⣻⣿⡿⣻⣿⡟⠁⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠈⠻⢿⣿⣿⣿⣿⣿⣿⣿⠇⠀⠀⠀⣀⠀⢁⣭⣷⡻⠙⣡⣾⠟⠋⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠉⠛⠿⠿⠛⠛⠁⠀⠀⠀⠀⠀⠈⠁⢀⣡⠰⠝⠋⠁⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠉⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀""".split("\n")
BITS = {(0, 0): 0x01, (0, 1): 0x02, (0, 2): 0x04, (1, 0): 0x08, (1, 1): 0x10, (1, 2): 0x20, (0, 3): 0x40, (1, 3): 0x80}

SIZE = 0.8                                                # how tall the logo is drawn (1: as it is above)
WIDE = 1.13                                               # and how much wider, so it looks round: letters are tall and thin
def shrink(art, kx, ky):
    """Braille art, kx times the width and ky times the height: a dot where at least half of what it covers had dots."""
    ink = {(c * 2 + dx, r * 4 + dy) for r, line in enumerate(art) for c, ch in enumerate(line)
           for (dx, dy), bit in BITS.items() if (ord(ch) - 0x2800) & bit}
    def on(x, y):
        spots = [(int((x + (i + 0.5) / 4) / kx), int((y + (j + 0.5) / 4) / ky)) for i in range(4) for j in range(4)]
        return sum(p in ink for p in spots) >= 8
    return ["".join(chr(0x2800 + sum(bit for (dx, dy), bit in BITS.items() if on(c * 2 + dx, r * 4 + dy)))
                    for c in range(math.ceil(len(art[0]) * kx))) for r in range(math.ceil(len(art) * ky))]
LOGO = shrink(BIG_LOGO, SIZE * WIDE, SIZE)
LOGO_W = len(LOGO[0])
_ink = [c * 2 + dx for line in LOGO for c, ch in enumerate(line) for (dx, _), bit in BITS.items() if (ord(ch) - 0x2800) & bit]
LOGO_MID = (min(_ink) + max(_ink) + 1) / 4                 # the middle of what's drawn, in columns

def strokes():
    """When the brush reaches each dot of the logo, 0 to 1: {(row, column, bit): when}. It starts at the thick end at
    the bottom and goes round clockwise; each bristle has its own pace, so the front is streaky."""
    dots, near = [], {}
    for r, line in enumerate(LOGO):
        for c, ch in enumerate(line):
            for (dx, dy), bit in BITS.items():
                if not (ord(ch) - 0x2800) & bit: continue
                x, y = (c * 2 + dx + 0.5) / (SIZE * WIDE) - 38, (r * 4 + dy + 0.5) / SIZE - 38.5; rad = math.hypot(x, y)
                along = (math.atan2(-x, y) - math.atan2(-3.5, 30)) % (2 * math.pi) / (2 * math.pi)
                dots.append(((r, c, bit), along, rad))
                for b in (-1, 0, 1): near.setdefault(int(along * 50) + b, []).append(rad)
    near = {b: sorted(v) for b, v in near.items()}; out = {}
    for dot, along, rad in dots:
        rads = near[int(along * 50)]; lo, hi = rads[len(rads) // 20], rads[-1 - len(rads) // 20]   # the stroke's width here
        across = max(-1, min(1, (rad - (lo + hi) / 2) / max(1, (hi - lo) / 2)))
        out[dot] = along * 0.88 + 0.08 * random.Random(round(across * 7)).random() + 0.04 * across ** 2
    lo, hi = min(out.values()), max(out.values())
    return {k: (v - lo) / (hi - lo) for k, v in out.items()}

def breath(t):
    """How full your lungs are, 0 to 1, t seconds into a breath: in, a moment's hold, and a slower out."""
    into, hold = BREATH * 0.4, BREATH * 0.08; ease = lambda p: (1 - math.cos(math.pi * min(1, max(0, p)))) / 2
    return ease(t / into) if t < into + hold else 1 - ease((t - into - hold) / (BREATH - into - hold))

def visit(url):
    """Open a link in the browser."""
    try: subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", url], stdin=subprocess.DEVNULL,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    except OSError: pass

def painted(when, part):
    """The logo with `part` (0 to 1) of the stroke painted."""
    cells = [[0] * LOGO_W for _ in LOGO]
    for (r, c, bit), t in when.items():
        if t <= part: cells[r][c] |= bit
    return ["".join(chr(0x2800 + b) for b in row) for row in cells]


# ── the app ───────────────────────────────────────────────────────────
class App:
    def __init__(self, scr, year):
        self.scr, self.year, self.shown = scr, year, None   # shown: the cursor, see cursor()
        self.answers, self.changed, self.msg = load(year), {}, ""
        self.ask = 0                                      # the prompt that's open (a number in ASKS)
        self.sel = next((n for n, sec in enumerate(SECTIONS) if not all(map(self.done, ids(sec)))), 0)   # the first unfinished
        self.top = 0
        self.left = None                                  # the way you've just turned to the overview, and from what
        self.links, self.gone = [], 0                     # links on the page: (row, column, where to); see key()
        self.drawn, self.waiting, self.wheeled = [], [], 0.0   # what's on screen; keys pressed during a slide; the last scroll
        self.keep(); scr.keypad(True)
        curses.use_default_colors()
        many = curses.COLORS >= 256
        curses.init_pair(1, 244 if many else -1, -1)      # black and white: your terminal's own text colour, and one grey
        self.accent = curses.A_NORMAL
        curses.init_pair(2, 250 if many else -1, -1)      # three brightnesses: full, half (what a box asks), low (the rest)
        self.half = curses.color_pair(2)
        self.dim = curses.color_pair(1) | (0 if many else curses.A_DIM)

    @property
    def past(self): return is_old(self.year)

    def keep(self):
        """A year you've opened stays in the archive, even with nothing written in it."""
        if self.past or os.path.exists(path(self.year)): return
        try: save(self.year, {})
        except (OSError, Damaged): pass                   # it'll say so when there's something to lose

    def done(self, qid): return bool(signed_on(self.answers) if qid == SIGN else self.answers.get(qid, "").strip())

    def write(self):
        if not self.changed: return
        try: save(self.year, self.changed)
        except (OSError, Damaged) as e: self.msg = tr("Not saved! {}", e); return
        self.changed = {}; self.msg = ""

    def put(self, y, x, text, attr=0):
        h, w = self.scr.getmaxyx()
        self.drawn.append((y, x, text, attr))
        if 0 <= y < h and x < w - 1:
            try: self.scr.addstr(y, x, clip(text, w - 1 - x), attr)
            except curses.error: pass

    def key(self, wait=1000):
        """The next key: a character, a curses key number, or a name (esc, word-left, ...).
        None: nothing for `wait` ms."""
        if self.waiting: return self.waiting.pop(0)
        self.scr.timeout(wait); asked = time.monotonic()
        try: k = self.scr.get_wch()
        except curses.error:                              # nothing, again and again without waiting: the terminal's gone
            self.gone = self.gone + 1 if time.monotonic() - asked < wait / 5000 else 0
            if self.gone > 50: raise KeyboardInterrupt
            return None
        self.gone = 0
        if k == "\x03": raise KeyboardInterrupt           # ctrl+c
        if k != "\x1b": return k
        self.scr.timeout(25); seq = ""                    # esc alone, or the start of an ⌥ key?
        try:
            while True:
                c = self.scr.get_wch()
                if not isinstance(c, str): return {curses.KEY_LEFT: "word-left", curses.KEY_RIGHT: "word-right",
                                                   curses.KEY_BACKSPACE: "word-del"}.get(c, "")
                seq += c
                if seq not in ("[", "O") and (seq[0] not in "[O" or c.isalpha() or c == "~"): break
        except curses.error: pass
        if not seq: return "esc"
        if seq == "[200~": return self.pasted()
        if seq[:2] == "[<":                               # the mouse: scrolling, or a click, which only does something on a link
            m = re.fullmatch(r"\[<0;(\d+);(\d+)M", seq)
            for y, x, url in self.links if m else ():
                if int(m[2]) - 1 == y and x <= int(m[1]) - 1 < x + len(url): visit(url)
            return {"[<64": WHEEL_UP, "[<65": WHEEL_DOWN}.get(seq.split(";")[0], "")
        plain = {"A": curses.KEY_UP, "B": curses.KEY_DOWN, "C": curses.KEY_RIGHT, "D": curses.KEY_LEFT}
        if len(seq) == 2 and seq[0] in "[O" and seq[1] in plain: return plain[seq[1]]   # arrows, the other way
        if seq in ("[Z", "[9;2u", "[27;2;9~"): return curses.KEY_BTAB   # ⇧tab, however the terminal says it
        if seq[:-1] == "[1;2" and seq[-1] in plain:       # ⇧ arrows
            return {"A": curses.KEY_SR, "B": curses.KEY_SF, "C": curses.KEY_SRIGHT, "D": curses.KEY_SLEFT}[seq[-1]]
        if seq == "b" or (seq[0] == "[" and seq[-1] == "D"): return "word-left"
        if seq == "f" or (seq[0] == "[" and seq[-1] == "C"): return "word-right"
        return "word-del" if seq in ("\x7f", "\x08") else ""

    def pasted(self):
        """What's being pasted, in one go: ("paste", text). A tab in it is a space, not the next box."""
        got, end = [], list("\x1b[201~"); self.scr.timeout(1000)
        try:
            while got[-6:] != end:
                c = self.scr.get_wch()
                if isinstance(c, str): got.append(c)
        except curses.error: pass
        text = "".join(got).removesuffix("\x1b[201~").replace("\r\n", "\n").replace("\r", "\n").replace("\t", " ")
        return "paste", "".join(c for c in text if c == "\n" or c.isprintable() or c in "\u200d\ufe0f")

    def frame(self, right, hints):
        """The top bar and the hints, [(keys, what they do)]. False if the window is too small."""
        self.scr.erase(); self.drawn, self.links = [], []; h, w = self.scr.getmaxyx()
        if h < MIN_H or w < MIN_W:
            self.put(h // 2, 1, tr("Make the window a bit bigger")); self.scr.refresh(); return False
        left, width = self.column()
        self.put(0, left, "▍YearCompass", self.accent | curses.A_BOLD)
        if self.past: self.put(0, left + 13, tr("[read-only]"), self.dim)
        self.put(0, left + width - dw(right), right, self.dim)
        self.hints(hints)
        return True

    def hints(self, hints):
        """The bottom bar: each key brighter than what it does, and quitting on the right, if there's room."""
        left, width = self.column(); y = self.scr.getmaxyx()[0] - 1; x = 0
        if self.msg: self.put(y, left, clip(self.msg, width), curses.A_BOLD); x = dw(self.msg) + 3
        else:
            for keys, does in hints:
                keys, does = [tr(key) for key in keys.split(" or ")], tr(does)
                if x + dw(tr(" or ").join(keys)) + 1 + dw(does) > width: break
                for i, key in enumerate(keys):
                    if i: self.put(y, left + x, tr(" or "), self.dim); x += dw(tr(" or "))
                    self.put(y, left + x, key, self.half); x += dw(key)
                self.put(y, left + x + 1, does, self.dim); x += dw(does) + 4
        leave = tr("quit"); at = width - dw(leave)
        if x + 7 <= at: self.put(y, left + at - 7, "ctrl+c", self.half); self.put(y, left + at, leave, self.dim)

    def cursor(self, on):
        """Shown (and blinking) or hidden."""
        if on == self.shown: return
        self.shown = on
        for v in (1, 2) if on else (0,):                  # 1 shows it, 2 makes it blink: some terminals need both
            try: curses.curs_set(v)
            except curses.error: pass

    def wheel(self):
        """Note a scroll. One flick sends many: True only for its first."""
        t = time.monotonic(); fresh = t - self.wheeled > QUIET; self.wheeled = t; return fresh

    def slide(self, old, way):
        """Slide from what was drawn before to what's drawn now, up (1) or down (-1). The bars stay where they are."""
        new, start = self.drawn, time.monotonic(); h, _ = self.scr.getmaxyx(); far = h - 2; self.cursor(False)
        while True:
            p = (time.monotonic() - start) / SLIDE; self.drawn = []
            if p >= 1 or self.waiting or self.scr.getmaxyx()[0] != h: break
            off = round(far * (1 - (1 - p) ** 3)) * way; self.scr.erase()   # quick, then settling
            for page, by in ((old, -off), (new, far * way - off)):
                for y, x, text, attr in page:
                    if 1 <= y < h - 1 and 1 <= y + by < h - 1: self.put(y + by, x, text, attr)
            for y, x, text, attr in new:
                if y in (0, h - 1): self.put(y, x, text, attr)
            self.scr.refresh(); k = self.key(15)
            if k in (WHEEL_UP, WHEEL_DOWN): self.wheel()  # the rest of the same flick
            elif k: self.waiting.append(k)                # typing already: straight there
        self.scr.erase(); self.drawn = []
        for bit in new: self.put(*bit)

    def terminal(self, on):
        """While the app's open: a blinking block for the cursor, scrolling and clicks sent to us (⇧ and drag still selects
        text), and what's pasted marked as pasted. Then back to how it was."""
        try: os.write(1, b"\x1b[1 q\x1b[?1000h\x1b[?1006h\x1b[?2004h" if on else b"\x1b[?2004l\x1b[?1006l\x1b[?1000l\x1b[0 q")
        except OSError: pass                              # the window's gone

    def centre(self, y, text, attr=0): self.put(y, max(0, (self.scr.getmaxyx()[1] - dw(text)) // 2), text, attr)

    def intro(self, show=None):
        """The first time: the logo, the welcome, get ready. After that just the logo."""
        years = f"{self.year} « | » {self.year + 1}"; first = show == "welcome" or not load_config().get("welcomed")
        pages = (self.opening, self.welcome, self.ready) if first else (self.opening,)
        for at, show_page in enumerate(pages):
            go = show_page(years)
            if go in (1, -1): self.front(max(0, at + go), go if at + go >= 0 else 0, self.drawn)   # scrolled: turning the pages from here
            if go != "next": break
        if first: save_config(welcomed=True)

    def art(self, y, x, lines, attr=0):
        """Dots. The blank braille between them is never drawn: old ncurses trips on it."""
        for i, line in enumerate(lines, y):
            for g in re.finditer("[^⠀]+", line): self.put(i, max(0, x) + g.start(), g.group(), attr)

    def faded(self, y, text, since, attr=0):
        """A centred line that comes in grey, then clear. since: seconds from when it's due."""
        if since > 0: self.centre(y, text, self.dim if since < 0.45 else attr)

    def opening(self, years, again=None, secs=3.5):
        """The logo paints itself and the title and the years come in. ⏎ hurries it along, then goes on.
        Returns next or skip, or 1 for a scroll on. again: as for welcome."""
        self.cursor(False); when, start = strokes(), time.monotonic()
        title, date_in = secs + 0.3, secs + 1.1; end = date_in + 0.5
        if again: start -= 60
        while True:
            t = time.monotonic() - start; h, w = self.scr.getmaxyx(); self.scr.erase(); self.drawn = []
            art = len(LOGO) if h >= len(LOGO) + 5 and w >= LOGO_W + 2 else 0
            if not art and t < secs: start -= secs; continue      # no room for the logo: straight to the words
            name_at, date_at = NAME, big(f"{self.year} «|» {self.year + 1}", "years")
            cover = h >= 31 and w >= max(len(name_at[0]), len(date_at[0])) + 4   # room for it all in big letters, like the booklet's
            if cover:
                spare = h - 5 - len(name_at) - art - len(date_at); a, b = max(1, min(5, spare * 3 // 10)), max(1, min(3, spare // 6))
                y1 = max(0, spare - a - b) // 2; y = y1 + len(name_at) + a; y2 = y + art + b
                if t > title: self.art(y1, (w - len(name_at[0])) // 2, name_at, self.dim if t < title + 0.45 else 0)
                if t > date_in: self.art(y2, (w - len(date_at[0])) // 2, date_at, self.dim)
            else:
                y = (h - art - 3) // 3
                self.faded(y + art, "YearCompass", t - title, curses.A_BOLD)
                self.faded(y + art + 1, years, t - date_in, self.dim)
            if art:
                part = 1 - (1 - min(1, t / secs)) ** 2.2          # quick, then slowing to a stop
                self.art(y, round((w - 1) // 2 + 0.5 - LOGO_MID), painted(when, part) if t < secs else LOGO)
            if t > end: self.hints([("tab or scroll", "next"), ("esc", "overview")] if again else [("⏎ or scroll", "next")])
            if again and again[0]: self.slide(again[1], again[0])
            again = again and (0, ()); self.scr.refresh(); k = self.key(33 if t < end + 0.1 else 1000)
            if again:
                go = self.turned(k)
                if go in (0, 1): return go                # nothing's before the cover
                continue
            if k == WHEEL_DOWN and self.wheel(): return 1
            if k in ("\n", "\r", " ", curses.KEY_ENTER):
                if t > end: return "next"
                start = time.monotonic() - end - 1                # still coming in: all of it now
            elif k == "esc": return "skip"

    def foot(self):
        """The row the page's bottom line is on, with air between it and the hints if the window has room."""
        h = self.scr.getmaxyx()[0]; return h - 3 if h >= 28 else h - 2 if h >= 16 else h - 1

    def page_line(self, number, left, width):
        """The booklet's foot: a line with the page number in the middle. Left out of very short windows."""
        h = self.scr.getmaxyx()[0]; text = f" « {number} » "; a = (width - len(text)) // 2
        if h >= 16: self.put(self.foot(), left, "─" * a + text + "─" * (width - a - len(text)), self.dim)

    def column(self):
        """What every page is set in, bars and all: the middle third of the window, or more if that's too narrow
        to write in. (left, width)"""
        w = self.scr.getmaxyx()[1]; width = max(20, min(w - 4, max(76, w // 3))) // 2 * 2; return max(0, (w - width) // 2), width

    def title_at(self): return 2 if self.scr.getmaxyx()[0] >= 16 else 1

    def top_line(self, text, attr=curses.A_BOLD):
        """A title, in the middle, and the line under it, in the same place on every page. Returns the row to start on."""
        y = self.title_at()
        left, width = self.column(); self.centre(y, text, attr); self.put(y + 1, left, "━" * width); return y + 3

    def welcome(self, years, again=None):
        """The welcome page: ⏎ brings in each question, then its whole answer. It scrolls if it doesn't fit.
        Returns next or skip. again: (the way it's turned to, from what), for a look back, all there: returns like turned()."""
        self.cursor(False); n, top, start, new = 0, 0, time.monotonic(), True   # n: the question that came in last
        if again: n, start, new = len(WELCOME) - 1, start - 60, False
        head_in, answer_in = 0.3, 1.5
        while True:
            h, _ = self.scr.getmaxyx(); left, width = self.column(); t = time.monotonic() - start
            used = 3 + h - self.foot()
            def page(upto, after):
                """The lines so far: (indent, text, style, the question it's part of, whether it's the question itself)."""
                out = []
                for q, (head, paras) in enumerate(WELCOME[:upto + 1]):
                    if q: out += [(0, "", 0, q, False)] * 2   # the questions, well apart
                    out += [(0, head, curses.A_BOLD, q, True)] + [(0, "", 0, q, False)] * after
                    for i, para in enumerate(paras):
                        if i: out.append((0, "", 0, q, False))
                        out += [(2, para[a:b].rstrip(), 0, q, False) for a, b in wrap(para, max(20, width - 4))]
                return out
            look = 1 if len(page(9, 1)) + used + 2 <= h else 0     # a gap under each question, if the window has room
            y0 = self.title_at(); room = max(1, h - used - y0)
            lines = page(n, look); first = next(y for y, l in enumerate(lines) if l[3] == n and l[4])
            most = max(0, len(lines) - room); done = t > answer_in + 0.45
            if new: top = min(first, most); new = False           # a new question is always in sight
            top = min(top, most)
            if self.frame(years, self.turning() if again else [("⏎ or scroll", "more" if top < most else "next"), ("esc", "skip")]):
                y1 = self.top_line(tr("Welcome")); self.page_line(2, left, width)
                for y, (x, text, attr, q, head) in enumerate(lines[top:top + room], y1):
                    since = t - (head_in if head else answer_in) if q == n else 9
                    if since > 0: self.put(y, left + x, text, self.dim if since < 0.45 else attr)
                if again and again[0]: self.slide(again[1], again[0])
                again = again and (0, ()); self.scr.refresh()
            k = self.key(1000 if done else 40)
            if again:
                go = self.turned(k)
                if go == 1 and top < most or go == -1 and top: top = max(0, top + go * max(1, room - 1))   # the rest of it first
                elif go is not None: return go
                continue
            if k == "esc": return "skip"
            if k in ("\n", "\r", " ", curses.KEY_ENTER):
                if not done: start -= 60                          # still coming in: all of it now
                elif top < most: top = min(most, top + room - 1)  # the rest of it first
                elif n == len(WELCOME) - 1: return "next"
                else: n += 1; start, new = time.monotonic(), True
            elif k in (WHEEL_UP, WHEEL_DOWN):                 # the rest of it first, then the next page
                if not self.wheel(): continue
                if k == WHEEL_UP and not top: return -1
                if k == WHEEL_UP: top = max(0, top - max(1, room - 1))
                elif n < len(WELCOME) - 1 or not done: n = len(WELCOME) - 1; start = time.monotonic() - 60
                elif top < most: top = min(most, top + max(1, room - 1))
                else: return 1
            elif k == curses.KEY_DOWN: top = min(most, top + 1)
            elif k == curses.KEY_UP: top = max(0, top - 1)

    def ready(self, years, again=None):
        """Get ready: ⏎ brings in each sentence; for the breaths a line grows and shrinks with you, five times.
        Returns next or skip. again: as for welcome."""
        self.cursor(False); n, start = 0, time.monotonic()   # the sentence that came in last, and when
        if again: n, start = len(READY) - 1, start - 60
        while True:
            t = time.monotonic() - start; h, _ = self.scr.getmaxyx(); counting = n == BREATHS and t < 1.5 + 5 * BREATH
            if self.frame(years, self.turning() if again else
                          [("⏎" if counting else "⏎ or scroll", "skip the breaths" if counting else "start" if n == len(READY) - 1 else "next"), ("esc", "skip")]):
                y1 = self.top_line(tr("Get ready")); self.page_line(3, *self.column())
                rows, count = ([0, 1, 2, 7, 10], 4) if h >= 20 else ([0, 1, 2, 5, 6], 3)
                y = max(4, min(max(y1 + 1, round(h * 0.26)), self.foot() - 2 - rows[-1]))   # about a quarter of the way down
                for i, text in enumerate(READY[:n + 1]): self.faded(y + rows[i], text, t - 0.2 if i == n else 9)
                if n >= BREATHS and (n > BREATHS or t > 1.5):
                    gone = t - 1.5 if counting else 5 * BREATH; b = min(4, int(gone / BREATH)); w = self.scr.getmaxyx()[1]
                    half = round((breath(gone - b * BREATH) if counting else 1) * 38) + 2   # half letters, each side of the middle
                    line = "╺" * (half % 2) + "━" * (half // 2 * 2 + 1) + "╸" * (half % 2)
                    if counting: self.put(y + count, w // 2, str(b + 1), curses.A_BOLD)
                    self.put(y + count + 1, w // 2 - len(line) // 2, line, 0 if counting else self.dim)
                if again and again[0]: self.slide(again[1], again[0])
                again = again and (0, ()); self.scr.refresh()
            k = self.key(50 if t < 1 or counting else 1000)
            if again:
                go = self.turned(k)
                if go is not None: return go
                continue
            if k == "esc": return "skip"
            if k in ("\n", "\r", " ", curses.KEY_ENTER):
                if counting: start = time.monotonic() - 1.5 - 5 * BREATH
                elif n == len(READY) - 1: return "next"
                else: n += 1; start = time.monotonic()
            elif k in (WHEEL_UP, WHEEL_DOWN) and self.wheel():
                if k == WHEEL_UP: return -1
                if n == len(READY) - 1: return 1
                n = len(READY) - 1; start = time.monotonic() - 60

    def contents(self):
        """Every section: ○ empty, ◐ started, ● all answered."""
        self.cursor(False)
        while True:
            n = sum(map(self.done, IDS))
            if self.frame(f"{self.year} « | » {self.year + 1}", [("↑↓", "move"), ("⏎", "open"), self.turning()[0], ("a", "archive")]):
                h, _ = self.scr.getmaxyx(); left, bw = self.column()
                y0 = self.title_at(); room = self.foot() - y0
                self.page_line(OVERVIEW_NO, left, bw)
                def page(apart, air):                     # the rows between sections, and around each part's title
                    lines, i = [("title", tr("Overview")), ("line", None)] + [("", None)] * air, 0
                    for part, secs in PAGES:
                        if i: lines += [("", None)] * (air + 1)
                        lines += [("part", (part, secs))] + [("", None)] * air
                        for j, sec in enumerate(secs):
                            if j: lines += [("", None)] * apart
                            lines.append((i, sec)); i += 1
                    return lines
                lines = next((p for p in (page(1, 1), page(0, 1)) if len(p) < room), page(0, 0))   # the roomiest that fits
                here = next(y for y, l in enumerate(lines) if l[0] == self.sel)
                if self.sel == 0: self.top = 0
                self.top = max(0, min(max(self.top, here - room + 2), here, len(lines) - room))
                for y, (i, sec) in enumerate(lines[self.top:self.top + room], y0):
                    if i == "": continue
                    if i == "line": self.put(y, left, "━" * bw); continue
                    if i == "title": self.centre(y, sec, curses.A_BOLD); continue
                    if i == "part":
                        count = f"{sum(all(map(self.done, ids(x))) for x in sec[1])}/{len(sec[1])}"
                        self.put(y, left, sec[0], curses.A_BOLD); self.put(y, left + bw - len(count), count, self.dim); continue
                    on = i == self.sel; qs = ids(sec); got = sum(map(self.done, qs)); name = clip(fill(sec[1], self.year), bw - 11)
                    if on: self.put(y, left, "▍", self.accent)
                    self.put(y, left + 2, "●" if got == len(qs) else "◐" if got else "○", self.accent if got else self.dim)
                    self.put(y, left + 4, name, curses.A_BOLD if on else 0)
                    if len(qs) > 1: said = f"{got}/{len(qs)}"; self.put(y, left + bw - len(said), said, self.dim)   # never what you wrote
                if self.left: self.slide(self.left[1], self.left[0])
                self.left = None
                self.scr.refresh()
            k = self.key()
            if k == curses.KEY_UP: self.sel = max(0, self.sel - 1)
            elif k == curses.KEY_DOWN: self.sel = min(len(SECTIONS) - 1, self.sel + 1)
            elif k == "a": self.archive(); continue
            elif k in ("\t", curses.KEY_BTAB, WHEEL_UP, WHEEL_DOWN):   # the pages before and after this one
                if k in (WHEEL_UP, WHEEL_DOWN) and not self.wheel(): continue
                if k in (curses.KEY_BTAB, WHEEL_UP): self.front()
                else:
                    self.sel = self.ask = 0
                    if self.divider(0, 1, self.drawn) == 1: self.page(1, self.drawn)
                self.cursor(False); continue
            elif k in ("\n", "\r", curses.KEY_ENTER):
                first = IDS.index(ids(SECTIONS[self.sel])[0]); size = len(SECTIONS[self.sel][3])
                self.ask = next((a for a in range(first, first + size) if not self.done(IDS[a])), first)
                self.page()
                self.cursor(False)
                if n < len(IDS) == sum(map(self.done, IDS)) and not self.changed:
                    self.msg = tr("Congratulations, you’ve just planned your year!")
                continue
            if k is not None and not self.changed: self.msg = ""
            if self.changed: self.write()                 # a save that failed is tried again

    def pick(self, title, rows, hints, at=0):
        """A page to choose from: rows are (what, about it). Returns (the key, the row): ⏎, esc or a letter in hints."""
        self.cursor(False)
        while True:
            if self.frame(f"{self.year} « | » {self.year + 1}", [("↑↓", "move"), *hints]):
                left, width = self.column(); y0 = self.top_line(title); room = max(1, self.foot() - y0 - 1); top = max(0, at - room + 1)
                for y, (what, said) in enumerate(rows[top:top + room], y0):
                    on = y - y0 + top == at
                    if on: self.put(y, left, "▍", self.accent)
                    self.put(y, left + 2, what, curses.A_BOLD if on else 0)
                    said = clip(said, width - dw(what) - 4); self.put(y, left + width - dw(said), said, self.dim)
                if self.scr.getmaxyx()[0] >= 16: self.put(self.foot(), left, "─" * width, self.dim)
                self.scr.refresh()
            k = self.key()
            if k is None: continue
            if not self.changed: self.msg = ""
            if k == curses.KEY_UP: at = max(0, at - 1)
            elif k == curses.KEY_DOWN: at = min(len(rows) - 1, at + 1)
            elif k in ("\n", "\r", curses.KEY_ENTER): return "⏎", at
            elif k == "esc" or k in [key for key, _ in hints]: return k, at

    def pick_kind(self, year):
        """The format to export a year in, or nothing for esc."""
        k, n = self.pick(tr("Export {}", f"{year} « | » {year + 1}"), [FORMATS[x][:2] for x in FORMATS], [("⏎", "export"), ("esc", "back")])
        return None if k == "esc" else list(FORMATS)[n]

    def archive(self):
        """The latest year and every one you've opened: ⏎ opens one (the old ones to read only), e exports it."""
        self.write(); at = None
        while True:
            years = sorted({self.year, default_year(), *archive()}, reverse=True); at = years.index(self.year) if at is None else at
            k, at = self.pick(tr("Archive"), year_rows(years),
                              [("⏎", "open"), ("e", "export"), ("esc", "overview")], at)
            if k == "esc": return
            year = years[at]
            if k == "⏎" and year == self.year: return
            if self.changed: self.write()
            if self.changed: continue                     # what's here couldn't be saved: stay with it
            try: answers = load(year)
            except (OSError, Damaged): self.msg = tr("{} can’t be read. It’s been left alone.", year); continue
            if k == "⏎":
                self.year, self.answers, self.top = year, answers, 0; self.keep()
                self.sel = next((n for n, sec in enumerate(SECTIONS) if not all(map(self.done, ids(sec)))), 0)
                return
            if not any(written(year, answers)): self.msg = tr("Nothing’s written there yet."); continue
            kind = self.pick_kind(year)
            if not kind: continue
            where = downloads(year, kind)
            try: export(year, answers, where); self.msg = tr("Saved: {}", where.replace(os.path.expanduser("~"), "~", 1))
            except OSError as e: self.msg = tr("Not saved! {}", e.strerror)

    def layout(self, sheet, width, room):
        """A page as the booklet has it: (boxes, titles), in rows from the first title. The page scrolls if it doesn't all fit.
        Boxes: (top, left, height with its prompt, width, prompt rows, text rows, the top of its section if it starts one).
        Titles: (row, section, the rows of the line about it)."""
        rows = []                                         # (section, its prompts side by side, box width, prompts, texts)
        for i in SHEETS[sheet]:
            n = ASKS[i][1]; sid = SECTIONS[n][0]; cols = ACROSS.get(sid, 1) if width >= 72 or sid == "words" else 1
            if not rows or rows[-1][0] != n or len(rows[-1][1]) == cols: rows.append((n, [], (width - 2 * cols) // cols, [], []))
            _, mine, bw, asks, texts = rows[-1]; mine.append(i)
            asks.append(wrap(fill(ASKS[i][3], self.year), width - 2 if sid == "words" else bw) if ASKS[i][3] else [])
            texts.append(wrap(self.answers.get(IDS[i], ""), bw - 4))
        tall = self.scr.getmaxyx()[0] >= 20
        about = {n: wrap(SECTIONS[n][2], width - 2) if tall and SECTIONS[n][2] else [] for n, *_ in rows}
        above = [max(map(len, asks)) for _, _, _, asks, _ in rows]   # boxes side by side start level, whatever their prompts
        needs = [2 + max(map(len, texts)) for *_, texts in rows]
        least = [max(need, 2 + LINES.get(SECTIONS[n][0], 0)) for need, (n, *_) in zip(needs, rows)]
        free = [SECTIONS[n][0] not in LINES for n, *_ in rows]   # these share what's left, all the same height
        for under, between in ((1, 1), (0, 1), (0, 0)):   # empty lines under a title, and between sections: the airiest that fits
            used = sum(1 + len(a) + under for a in about.values()) + between * (len(about) - 1) + sum(above)
            used += sum(l for l, f in zip(least, free) if not f)
            share = (room - used) // max(1, sum(free))
            if share >= 4: break
        share = max(3, share); boxes, titles, y = [], [], 0
        for (n, mine, bw, asks, texts), up, low, rest in zip(rows, above, least, free):
            if not titles or titles[-1][1] != n:
                if titles: y += between
                start = y; titles.append((y, n, about[n])); y += 1 + len(about[n]) + under
            else: start = y
            high = up + (max(low, share) if rest else low)
            for c, (ask, text) in enumerate(zip(asks, texts)):
                boxes.append((y, 2 + c * (bw + 2), high, bw, [(0, 0)] * (up - len(ask)) + ask, text, start))
            y += high
        return boxes, titles

    def turning(self):
        """The hints on a page with nothing to write on."""
        return [("tab/⇧tab or scroll", "pages"), ("esc", "overview")]

    def turned(self, k):
        """Which way a key turns such a page: 1 on, -1 back, 0 to the overview, None not at all."""
        if k in (WHEEL_UP, WHEEL_DOWN) and not self.wheel(): return None
        if k == "esc": return 0
        if k in ("\n", "\r", "\t", " ", curses.KEY_ENTER, curses.KEY_DOWN, WHEEL_DOWN): return 1
        return -1 if k in (curses.KEY_BTAB, curses.KEY_UP, WHEEL_UP) else None

    def front(self, at=2, way=-1, old=None):
        """The pages before the overview, all there already: 0 the cover, 1 welcome, 2 get ready. Returns when it's the overview again."""
        years = f"{self.year} « | » {self.year + 1}"; old = self.drawn if old is None else old
        while at < 3:
            way = (self.opening, self.welcome, self.ready)[at](years, (way, old)); old = self.drawn
            if way == 0: return
            at += way
        self.left = (1, old)

    def divider(self, part, way=0, old=()):
        """The page that opens a part: its name and its year, large. Returns 1 to go on, -1 to go back, 0 for the overview."""
        self.cursor(False); year = big(str(self.year + part), "years")
        while True:
            if self.frame(f"{self.year} « | » {self.year + 1}", self.turning()):
                h, w = self.scr.getmaxyx(); top = self.top_line(PAGES[part][0])
                self.art(max(top, round(h * 0.54) - 3), (w - len(year[0])) // 2, year)
                self.page_line(PART_NO[part], *self.column())
                if way: self.slide(old, way)
                way = 0; self.scr.refresh()
            go = self.turned(self.key())
            if go == -1 and not part: self.left = (-1, self.drawn); return 0   # before the first part is the overview
            if go is not None: return go

    def sign_gap(self): return 4 if self.scr.getmaxyx()[0] >= 30 else 2   # rows from the date down to the signature

    def credits(self, room, width):
        """The end of the booklet, as airy as there's room for: [(text, style)]. Nothing if it doesn't fit."""
        for air, ruled in ((1, True), (0, True), (0, False)):
            out = []
            for i, block in enumerate(CREDITS):
                if ruled and i in (0, 3): out += [("", 0)] * (air if i else 0) + [("─" * width, self.dim)]
                out += [("", 0)] * air
                for text in block:
                    out += [(text[a:b].rstrip(), curses.A_BOLD | curses.A_UNDERLINE if text.startswith("http") else self.half) for a, b in wrap(text, width)]
            out += [("", 0)] * air
            if len(out) <= room: return out
        return []

    def page(self, turn=0, old=()):
        """A page of boxes to write in, with one section or more. Arrows move in the box's text, tab and ⇧tab go from prompt
        to prompt, on into the next page too; scrolling turns the page, to its first box. Only esc, or signing at the very end, goes back to the overview."""
        pos, want, scroll = len(self.answers.get(IDS[self.ask], "")), None, 0   # turn: which way the page is turning, from what (old)
        while True:
            qid, self.sel, _, _ = ASKS[self.ask]; sheet = SHEET_OF[self.ask]; asks = SHEETS[sheet]; first = asks[0]; nth = self.ask - first
            sec, signing = SECTIONS[self.sel], qid == SIGN; last = SECTIONS[ASKS[asks[-1]][1]][0]   # the page's last section
            text = self.answers.get(qid, ""); pos = min(pos, len(text))
            h, w = self.scr.getmaxyx(); side, full = self.column(); part = PART[self.sel]
            head = 3 if h >= 24 else 0                    # the part's name heads every page, as in the booklet
            note = wrap(NOTES[sec[0]], full) if sec[0] in NOTES and h >= 16 else []
            foot = self.foot(); under = foot - len(note) - (1 if note and h >= 28 else 0)   # where the note goes, clear of the line
            after, titles = [], []
            if signing:                                   # no box here: the date, the signature and the booklet's last words
                y0 = 6 + head if h >= 20 else 3; bw = min(full, 56); rows = wrap(text, min(28, bw // 2))   # you sign on the right
                tall = 3 + self.sign_gap() + len(rows); end = self.credits(under - y0 - tall, full)
                y0 += min(4, max(0, under - y0 - tall - len(end)) // 3); room = max(1, under - y0 - len(end))
                boxes = [(0, (full - bw) // 2, tall, bw, [], rows, 0)]
            else:
                y0 = (2 if h >= 20 else 1) + head
                share = [("─" * full, self.dim), ("", 0), *((CREDITS[1][0][a:b].rstrip(), self.half) for a, b in wrap(CREDITS[1][0], full)),
                         ("https://yearcompass.com", curses.A_BOLD | curses.A_UNDERLINE), ("", 0)] if last == "goodbye" else []
                tight, words = [bit for bit in share if bit[0]], AFTER.get(last, [])   # without its empty lines
                for after, end in ((words, share), (words, tight), ([], share), ([], tight), ([], [])):   # what follows the boxes: what fits
                    room = max(1, under - y0 - len(end) - (len(after) + 2 if after else 0))
                    boxes, titles = self.layout(sheet, full, room)
                    if boxes[-1][0] + boxes[-1][2] <= room: break
            top, left, tall, _, asked, rows, start = boxes[nth]; r = row_of(rows, pos)
            line = top + 1 + len(asked) + r + (self.sign_gap() if signing else 0)
            hints = [("⏎", "sign")] * (not self.past) + [("⇧tab", "back")] if signing else [("tab/⇧tab", "boxes")]
            hints += [("scroll", "pages"), ("esc", "overview")]
            if self.frame(f"{self.year} « | » {self.year + 1}", hints):
                if head: self.top_line(PAGES[part][0], curses.A_BOLD if not sheet or PART[ASKS[first - 1][1]] != part else self.dim)   # bright on the part's first page, then grey
                if signing:
                    if h >= 20: self.centre(2 + head, sec[1], curses.A_BOLD)
                    self.centre(4 + head if h >= 20 else 1, sec[2])
                for y, (t, attr) in enumerate(end, under - len(end)):
                    self.centre(y, t, attr)
                    if t.startswith("http"): self.links.append((y, (w - len(t)) // 2, t))
                self.page_line(SHEET_NO[sheet], side, full)
                for y, (a, b) in enumerate(note, under): self.put(y, side, NOTES[sec[0]][a:b].rstrip(), self.dim)
                for y, t in enumerate(after, y0 + room + 1): self.centre(y, t, curses.A_BOLD if t == after[0] else 0)
                if top + tall - start <= room: scroll = min(max(scroll, top + tall - room), start)   # the whole box, and its section's title
                elif tall <= room: scroll = min(max(scroll, top + tall - room), top)   # or just the box
                else: scroll = min(max(scroll, line + 2 - room), line)                 # or the line being written
                scroll = max(0, min(scroll, boxes[-1][0] + boxes[-1][2] - room))
                def put(y, x, t, attr=0):
                    if 0 <= y - scroll < room: self.put(y0 + y - scroll, side + x, t, attr)
                for y, n, about in titles:
                    put(y, 0, fill(SECTIONS[n][1], self.year), curses.A_BOLD)
                    for j, (a, b) in enumerate(about, 1): put(y + j, 2, SECTIONS[n][2][a:b].rstrip(), self.dim)
                    mine = [i for i in asks if ASKS[i][1] == n]
                    if n == self.sel and len(mine) > 1:   # level with the title
                        count = tr("{} of {}", mine.index(self.ask) + 1, len(mine)); put(y, full - len(count), count, self.dim)
                for i, (t, x, hh, bw, ask, txt, _) in enumerate(boxes):
                    on = i == nth; edge = 0 if on else self.dim
                    nw, ne, sw, se, across, down = "┏┓┗┛━┃" if on else "┌┐└┘─│"
                    prompt, answer = fill(ASKS[first + i][3], self.year), self.answers.get(IDS[first + i], "")
                    y = t + 1 + len(ask)                  # its first line of text
                    if signing:                           # as in the booklet: the date, then lower down on the right, your name
                        put(y, x, tr("Date: {}", signed_on(self.answers)), self.half); y += self.sign_gap()
                        mid = x + bw - min(28, bw // 2) // 2; put(y + len(txt), mid - len(prompt) // 2, prompt, self.half)
                        signed = min(mid - len(prompt) // 2, x + bw - max(dw(answer[a:b]) for a, b in txt))   # it starts over the s of signature
                        put(y, signed - 2, "✕")           # sign here
                        for j, (a, b) in enumerate(txt): put(y + j, signed, script(answer[a:b]))
                        continue
                    for j, (a, b) in enumerate(ask, t): put(j, x, prompt[a:b].rstrip(), self.half)   # above its box
                    put(y - 1, x, nw + across * (bw - 2) + ne, edge); put(t + hh - 1, x, sw + across * (bw - 2) + se, edge)
                    for j in range(y, t + hh - 1): put(j, x, down, edge); put(j, x + bw - 1, down, edge)
                    for j, (a, b) in enumerate(txt, y): put(j, x + 2, answer[a:b].rstrip())
                col = min(dw(text[rows[r][0]:pos]), boxes[nth][3] - 4)
                if turn: self.slide(old, turn)
                turn = 0; self.cursor(True)
                try: self.scr.move(y0 + line - scroll, side + (signed if signing else left + 2) + col)
                except curses.error: pass
                self.scr.refresh()
            k = self.key()
            if k is None: self.write(); continue
            new, go = None, None
            k = {curses.KEY_SR: curses.KEY_UP, curses.KEY_SF: curses.KEY_DOWN, curses.KEY_SLEFT: curses.KEY_LEFT,
                 curses.KEY_SRIGHT: curses.KEY_RIGHT}.get(k, k)   # ⇧ arrows are just arrows
            if k == "esc": self.write(); return
            elif qid == SIGN and k in ("\n", "\r", curses.KEY_ENTER):
                if not text.strip() or self.past: continue
                self.answers[SIGNED] = self.changed[SIGNED] = date.today().isoformat(); self.write()
                self.msg = self.msg or tr("Congratulations, you’ve just planned your year!"); return
            elif k in ("\t", curses.KEY_BTAB, WHEEL_UP, WHEEL_DOWN):
                if k in ("\t", curses.KEY_BTAB): to = self.ask + (1 if k == "\t" else -1)   # on into the next page too
                else:                                     # the rest of the page first, if it doesn't all fit; then the next
                    if not self.wheel(): continue
                    way = 1 if k == WHEEL_DOWN else -1; more = []
                    if way > 0 and boxes[-1][0] + boxes[-1][2] > scroll + room: more = [i for i, b in enumerate(boxes) if b[0] > top]
                    if way < 0 and scroll: more = [i for i, b in enumerate(boxes) if b[0] < top][::-1]
                    if more: to = first + more[0]
                    elif sheet + way < len(SHEETS): to = SHEETS[sheet + way][0] if sheet + way >= 0 else -1
                    else: continue
                if to >= len(IDS): continue
                self.write(); way = 1 if to > self.ask else -1
                if to < 0 or PART[ASKS[to][1]] != PART[self.sel]:   # past the page that opens a part
                    went = self.divider(PART[self.sel] if way < 0 else PART[ASKS[to][1]], way, self.drawn)
                    if not went: return
                    if went != way: to = self.ask         # and back again
                    scroll, turn, old = 0, went, self.drawn; self.cursor(True)
                elif SHEET_OF[to] != sheet: scroll, turn, old = 0, way, self.drawn
                self.ask = to
                pos, want = len(self.answers.get(IDS[to], "")), None
            elif k in (curses.KEY_UP, curses.KEY_DOWN):
                want = dw(text[rows[r][0]:pos]) if want is None else want
                to = r + (1 if k == curses.KEY_DOWN else -1)
                if to < 0: pos = 0
                elif to == len(rows): pos = len(text)
                else: pos = at_col(text, rows[to], want, to == len(rows) - 1 or rows[to + 1][0] > rows[to][1])
                continue
            elif k == curses.KEY_LEFT: go = max(0, pos - 1)
            elif k == curses.KEY_RIGHT: go = min(len(text), pos + 1)
            elif k == "word-left": go = word_left(text, pos)
            elif k == "word-right": go = word_right(text, pos)
            elif k in (curses.KEY_HOME, "\x01"): go = text.rfind("\n", 0, pos) + 1
            elif k in (curses.KEY_END, "\x05"): go = (text + "\n").index("\n", pos)
            elif k in (curses.KEY_BACKSPACE, "\x7f", "\x08"):
                if pos: new, go = text[:pos - 1] + text[pos:], pos - 1
            elif k == curses.KEY_DC: new, go = text[:pos] + text[pos + 1:], pos
            elif k in ("word-del", "\x17"): go = word_left(text, pos); new = text[:go] + text[pos:]
            elif k in ("\n", "\r", curses.KEY_ENTER): new, go = text[:pos] + "\n" + text[pos:], pos + 1
            elif isinstance(k, tuple):                    # pasted
                add = " ".join(k[1].split()) if qid == SIGN else k[1]
                new, go = text[:pos] + add + text[pos:], pos + len(add)
            elif isinstance(k, str) and len(k) == 1 and (k.isprintable() or k in "\u200d\ufe0f"):
                new, go = text[:pos] + k + text[pos:], pos + 1
            if new is not None and self.past: continue    # read-only
            if go is not None: pos, want = go, None
            if new is not None and new != text:
                self.answers[qid] = self.changed[qid] = new
                if qid == SIGN and self.answers.get(SIGNED): self.answers[SIGNED] = self.changed[SIGNED] = ""   # sign again


def run(year, show=None):
    ends = (signal.SIGTERM, signal.SIGHUP)                # the window closed: save first
    def stop(*_):
        for s in ends: signal.signal(s, signal.SIG_IGN)   # once is enough: don't interrupt the saving
        raise KeyboardInterrupt
    for s in ends: signal.signal(s, stop)
    left = {}
    def go(scr):
        app = App(scr, year)
        try:
            curses.raw(); app.terminal(True)                # raw: ctrl+s and ctrl+z do nothing, rather than freeze or leave it
            if show != "overview": app.intro(show)
            app.contents()           # until ctrl+c, which works everywhere
        except KeyboardInterrupt: pass
        finally: app.write(); left.update(app.changed); app.terminal(False)   # save first
    try:                                                  # old ncurses (python.org's on a Mac) breaks long lines of ━ where
        curses.setupterm()                                # the terminal can repeat a character (Ghostty): do without that
        if curses.tigetstr("rep"): os.environ["TERM"] = "xterm-256color"
    except curses.error: pass
    curses.wrapper(go)
    if left:                                              # couldn't save: don't lose it
        print(tr("YearCompass couldn't save these answers, so here they are:") + "\n")
        for qid, text in left.items(): print(f"[{qid}]\n{text}\n")
        return 1
    return 0


def choose(ask, rows, at=0):
    """A list under the prompt, in the shell itself: ↑↓ and ⏎. Rows are (what, about it). Returns which, or None for esc.
    It's gone once you've chosen."""
    fd, drawn = sys.stdin.fileno(), 0; before = termios.tcgetattr(fd); wide = max(dw(what) for what, _ in rows)
    def say(text): sys.stdout.write(text); sys.stdout.flush()
    def clear(): return f"\x1b[{drawn}A\r\x1b[J" if drawn else ""
    try:
        tty.setcbreak(fd); say("\x1b[?25l")               # keys as they're pressed, and no cursor
        while True:
            cols, high = shutil.get_terminal_size(); room = max(1, min(len(rows), high - 2)); top = max(0, at - room + 1)
            out = [f"\x1b[1m{clip(ask, cols - 1)}\x1b[0m"]
            for n, (what, said) in enumerate(rows[top:top + room], top):
                line = clip(f"{'›' if n == at else ' '} {what}{' ' * (wide - dw(what))}   {said}", cols - 1); cut = wide + 2
                out.append(f"\x1b[{'1' if n == at else '38;5;250'}m{line[:cut]}\x1b[0m\x1b[38;5;244m{line[cut:]}\x1b[0m")
            say(clear() + "\n".join(out) + "\n"); drawn = len(out)
            got = os.read(fd, 64)
            if not got: return None                       # the terminal's gone
            for k in re.findall(rb"\x1b[\[O].|\x1b|[^\x1b]", got, re.S):
                if k in (b"\x1b[A", b"\x1bOA"): at = max(0, at - 1)
                elif k in (b"\x1b[B", b"\x1bOB"): at = min(len(rows) - 1, at + 1)
                elif k in (b"\r", b"\n"): return at
                elif k == b"\x1b": return None
    except KeyboardInterrupt: return None
    finally: say(clear() + "\x1b[?25h"); termios.tcsetattr(fd, termios.TCSADRAIN, before)

def has_words(year):
    try: return any(written(year, load(year)))
    except (OSError, Damaged): return False

def choose_export(year, kind):
    """Asks for the year, the format, or both, whichever weren't given. None if you leave."""
    ask, years = year is None, [y for y in archive() if has_words(y)]
    while True:
        if ask:
            at = choose(tr("Export which year?"), year_rows(years))
            if at is None: return None
            year = years[at]
        if kind: return year, kind
        at = choose(tr("Export {} as?", f"{year} « | » {year + 1}"), [f[:2] for f in FORMATS.values()])
        if at is not None: return year, list(FORMATS)[at]
        if not ask: return None                           # esc: back to the years, if you chose one


def speak(language):
    """Put everything in Catalan, or leave it in English. Once, before anything's shown."""
    global PAGES, SECTIONS, ASKS, WELCOME, READY
    if language != "ca": return
    WORDS.update(catalan.WORDS)
    PAGES = [(tr(part), [(sid, tr(title), tr(line), [(i, tr(ask)) for i, ask in asks]) for sid, title, line, asks in secs]) for part, secs in PAGES]
    SECTIONS = [sec for _, secs in PAGES for sec in secs]
    ASKS = [(qid, n, k, tr(ask)) for qid, n, k, ask in ASKS]
    WELCOME = [(tr(head), [tr(para) for para in paras]) for head, paras in WELCOME]
    READY = [tr(line) for line in READY]
    for texts in (NOTES, FORMATS, AFTER):
        for key, text in texts.items():
            texts[key] = tr(text) if isinstance(text, str) else type(text)(tr(t) if isinstance(t, str) else t for t in text)
    CREDITS[:] = [[tr(line) for line in block] for block in CREDITS]

def help_text(colour):
    """yc help. In a terminal, the title's bold and what each command does is darker than the command."""
    text = (catalan.HELP if WORDS else __doc__).strip()
    if not colour: return text
    title, rest = text.split("\n", 1)
    rest = re.sub(r"(?m)^(  yc(?: \w+)? {2,})(.+)$", "\\1\x1b[38;5;244m\\2\x1b[0m", rest)
    return f"\x1b[1m{title}\x1b[0m\n" + re.sub(r"(?m)^  (?!yc)(.+)$", "  \x1b[38;5;244m\\1\x1b[0m", rest)

def main(args):
    os.umask(0o077)
    os.environ.setdefault("ESCDELAY", "25")
    language = "ca" if load_config().get("language") == "ca" else "en"
    picked = next((CALLED[a.lower()] for a in args if a.lower() in CALLED), None)
    if "language" in args and not picked:
        if not (sys.stdin.isatty() and sys.stdout.isatty()): print(LANGUAGES[language]); return 0
        at = choose(catalan.WORDS["Language"] if language == "ca" else "Language", [(name, "") for name in LANGUAGES.values()], list(LANGUAGES).index(language))
        if at is None: return 0
        picked = list(LANGUAGES)[at]
    if picked: language = picked; save_config(language=language)   # from now on
    speak(language); args = [a for a in args if a != "language" and a.lower() not in CALLED]
    if picked and not args and not (sys.stdin.isatty() and sys.stdout.isatty()): print(LANGUAGES[language]); return 0
    year = cmd = kind = where = None
    for a in args:
        end = a.rpartition(".")[2].lower()
        if len(a) == 4 and a.isascii() and a.isdigit() and 1900 <= int(a) <= 9998: year = int(a)
        elif a in ("archive", "export", "where", "welcome") and cmd is None: cmd = a
        elif a in ("help", "-h", "--help"): print(help_text(sys.stdout.isatty())); return 0
        elif end in FORMATS and kind is None: kind, where = end, a if "." in a else None
        else: print(tr("yc: what's '{}'? try: yc help", a), file=sys.stderr); return 2
    if kind and cmd != "export": print(tr("yc: to export, say so: yc export {}", where or kind), file=sys.stderr); return 2
    here = sys.stdin.isatty() and sys.stdout.isatty()     # not going into a file or another program
    asked, year = year, year or default_year()
    if cmd == "where": print(path(year)); return 0
    if year > default_year(): print(tr("{} opens on 1 December {}.", f"{year} « | » {year + 1}", year), file=sys.stderr); return 1
    if cmd == "archive" and not here:                     # just the list
        for y in archive(): print(f"{y} « | » {y + 1}   {about(y)}")
        if not archive(): print(tr("Nothing written yet."))
        return 0
    try:
        if cmd == "export":
            if here and not (asked and kind):
                if not asked and not any(map(has_words, archive())): print(tr("Nothing written yet.")); return 1
                got = choose_export(asked, kind)
                if not got: return 0                      # left without choosing
                year, kind = got
            answers = load(year)
            if not any(written(year, answers)): print(tr("Nothing written for {} yet. Try: yc archive", f"{year} « | » {year + 1}"), file=sys.stderr); return 1
            if not where and not here: sys.stdout.write(FORMATS[kind or "md"][2](year, answers)); return 0
            where = where or downloads(year, kind)
            try: export(year, answers, where)
            except FileExistsError: print(tr("yc: {} is already there, so it's been left alone", where), file=sys.stderr); return 1
            except OSError as e: print(tr("yc: can't write {}: {}", where, e.strerror), file=sys.stderr); return 1
            print(tr("Saved: {}", where)); return 0
        if here and cmd != "archive" and is_old(year) and not os.path.exists(path(year)):
            print(tr("Nothing written for {} yet. Try: yc archive", f"{year} « | » {year + 1}"), file=sys.stderr); return 1
        if not here:
            print(tr("YearCompass needs a terminal (or: yc export)"), file=sys.stderr); return 2
        if cmd == "archive":
            years = sorted({default_year(), *archive()}, reverse=True); at = choose(tr("Open which year?"), year_rows(years))
            if at is None: return 0
            year, cmd = years[at], "overview"             # straight there, without the logo
        return run(year, cmd)
    except Damaged as e:
        print(tr("YearCompass can't read {} ({}).\nIt's been left alone. The last copy: {}", path(year), e,
                 os.path.join(DIR, "backups", f"{year}.json")), file=sys.stderr)
        return 1
    except OSError as e: print(tr("YearCompass can't open {}: {}", path(year), e.strerror), file=sys.stderr); return 1


if __name__ == "__main__":
    import locale
    locale.setlocale(locale.LC_ALL, "")
    sys.exit(main(sys.argv[1:]))
