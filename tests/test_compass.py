"""Run from the folder above: uv run --no-project --with pytest --with pyte pytest (about 4 minutes)"""
import ast, fcntl, json, os, pty, random, re, select, struct, subprocess, sys, termios, time
from datetime import date
import pyte, pytest
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import compass as c


@pytest.fixture
def home(tmp_path, monkeypatch):
    monkeypatch.setattr(c, "DIR", str(tmp_path / "d")); return tmp_path / "d"


def test_ids_are_unique(): assert len(set(c.IDS)) == len(c.IDS)
def test_year(): assert (c.default_year(date(2026, 12, 2)), c.default_year(date(2027, 1, 9))) == (2026, 2026)


def test_a_new_one_opens_in_december():
    assert [c.default_year(d) for d in (date(2026, 11, 30), date(2026, 12, 1), date(2027, 11, 30))] == [2025, 2026, 2026]


def test_old(): assert not c.is_old(2025, date(2026, 12, 31)) and c.is_old(2025, date(2027, 1, 1)) and not c.is_old(2026, date(2027, 12, 31))


def test_wrap_covers_everything():
    rng = random.Random(1)
    for _ in range(3000):
        t = "".join(rng.choice("ab é好 \n") for _ in range(rng.randrange(40))); w = rng.randrange(2, 12)
        rows = c.wrap(t, w)
        assert "".join(t[a:b] for a, b in rows) == t.replace("\n", "")
        assert all(c.dw(t[a:b].rstrip()) <= w for a, b in rows)
        for p in range(len(t) + 1):
            a, b = rows[c.row_of(rows, p)]; assert a <= p <= b


def test_save_merges_and_is_private(home):
    c.save(2026, {"proud": "a"}); c.save(2026, {"hard": "b"})
    assert c.load(2026) == {"proud": "a", "hard": "b"}
    assert os.stat(c.path(2026)).st_mode & 0o077 == 0


def test_damaged_is_never_overwritten(home):
    home.mkdir(); (home / "2026.json").write_text("{oops")
    with pytest.raises(c.Damaged): c.save(2026, {"proud": "a"})
    assert (home / "2026.json").read_text() == "{oops"


class Term:
    def __init__(self, d, w=90, h=34, welcomed=True, args=("2026",), **env):
        if welcomed and not (d / "config.json").exists(): (d / "config.json").write_text('{"welcomed": true}')
        self.screen = pyte.Screen(w, h); self.stream = pyte.ByteStream(self.screen)
        self.m, s = pty.openpty(); fcntl.ioctl(s, termios.TIOCSWINSZ, struct.pack("HHHH", h, w, 0, 0))
        env = {**os.environ, "COMPASS_DIR": str(d), "TERM": "screen-256color", "LC_ALL": "en_US.UTF-8", **env}
        self.p = subprocess.Popen([sys.executable, os.path.join(HERE, "compass.py"), *args],
                                  stdin=s, stdout=s, stderr=s, env=env, start_new_session=True)
        os.close(s)
        select.select([self.m], [], [], 5); self.read(0.3) if h < 22 else time.sleep(0.3)
        if args != ("2026",): self.read(0.3)
        elif welcomed:
            self.send("\x1b")                              # skip the painting
            if w >= c.MIN_W: assert "Overview" in self.text, self.text
    def read(self, secs=0.12):
        """Until the screen has been still for this long."""
        while select.select([self.m], [], [], secs)[0]:
            try: got = os.read(self.m, 65536)
            except OSError: return
            if not got: return                             # it's quit
            self.stream.feed(got)
    def send(self, keys): os.write(self.m, keys.encode()); self.read()
    def flick(self, way):
        """A scroll: many at once, which turn one page."""
        time.sleep(0.2); self.send(f"\x1b[<{65 if way > 0 else 64};20;9M" * 8)
    def open(self):
        """⏎ on the list, and past the page that opens a part, if that comes first."""
        self.send("\r")
        if "tab/⇧tab boxes" not in self.text: self.send("\r")
    def tab(self, i):
        """On from prompt i, and past the page that opens the next part."""
        self.send("\t")
        if i + 1 < len(c.IDS) and c.PART[c.ASKS[i][1]] != c.PART[c.ASKS[i + 1][1]]: self.send("\t")
    def quit(self): self.send("\x03"); assert self.p.wait(3) == 0
    @property
    def text(self): return "\n".join(self.screen.display)


def answers(d): return json.loads((d / "2026.json").read_text())["answers"]


def test_write_move_and_quit(tmp_path):
    t = Term(tmp_path); assert "q " not in t.screen.display[-1]; t.open(); t.send("año nuevo\rq is a letter"); t.send("\x1bOA"); t.send("\x01"); t.send("¡")
    t.send("\t"); t.send("one two"); t.send("\x1b\x7f"); t.send("2")
    print(t.text); t.send("\x1b"); print(t.text)
    assert "●" in t.text and "◐" in t.text and "1/8" in t.text
    assert "nuevo" not in t.text      # the overview never shows what you wrote
    t.quit()
    assert answers(tmp_path) == {"calendar.all": "¡año nuevo\nq is a letter", "areas.family": "one 2"}


@pytest.mark.parametrize("how", ["terminate", "close"])
def test_closing_the_window_saves(tmp_path, how):
    t = Term(tmp_path); t.open(); t.send("kept")
    if how == "terminate": t.p.terminate(); t.read(1)
    else: os.close(t.m); t.p.send_signal(1)
    t.p.wait(5)
    assert answers(tmp_path) == {"calendar.all": "kept"}


def test_small_windows(tmp_path):
    for w, h in ((20, 5), (44, 12)):
        t = Term(tmp_path, w, h); t.open(); t.send("x" * 200); t.send("\x1b")
        for _ in range(26): t.send("\x1b[B") if h > 5 else None
        print(t.text); assert t.p.poll() is None
        if h > 5: assert "▍ ○ Signature" in t.text
        t.quit()


def test_every_prompt_by_tab_then_export(tmp_path, monkeypatch):
    t = Term(tmp_path); t.open()
    for i in range(len(c.IDS)): t.send(f"answer {i}."); t.tab(i) if i < len(c.IDS) - 1 else t.send("\r")
    print(t.text); assert "12/12" in t.text and "7/7" in t.text and "○" not in t.text and "Congratulations" in t.text
    t.quit()
    monkeypatch.setattr(c, "DIR", str(tmp_path)); got = c.load(2026)
    assert got.pop(c.SIGNED) == date.today().isoformat()
    assert list(got.values()) == [f"answer {i}." for i in range(len(c.IDS))]
    md = c.markdown(2026, got); assert all(v in md for v in got.values()) and "\n- answer" in md and "{" not in md


def test_look(tmp_path):
    t = Term(tmp_path); t.send("\x1b[B" * 2); t.open(); t.send("\t"); t.send("patience"); print(t.text)
    assert "2 of 6" in t.text and "┏" in t.text and "┌" in t.text


def test_arrows_stay_in_the_box(tmp_path):
    U, D, R, L = "\x1bOA", "\x1bOB", "\x1bOC", "\x1bOD"
    t = Term(tmp_path); t.send(R); assert "Overview" in t.text      # → doesn't open, ⏎ does
    t.send(D); t.open(); t.send("ab"); t.send(R * 3 + D * 3); assert "1 of 8" in t.text
    t.send(L * 5 + U * 3); assert "1 of 8" in t.text; t.send("-")
    t.send("\t"); assert "2 of 8" in t.text and "●" not in t.text and "○" not in t.text
    t.send("\x1b[Z"); assert "1 of 8" in t.text
    for _ in range(8): t.send("\t")
    assert "Six sentences" in t.text and "1 of 6" in t.text   # tab from the last box: the next section's first
    t.send("\x1b[Z"); assert "8 of 8" in t.text; t.send("\x1b"); assert "▍ ◐ This is what my last year was about" in t.text
    t.quit()
    assert answers(tmp_path) == {"areas.family": "-ab"}


@pytest.mark.parametrize("w,h", [(44, 12), (80, 24), (130, 40)])
def test_every_page_at_every_size(tmp_path, w, h):
    t = Term(tmp_path, w, h); t.open()
    for i in range(len(c.IDS)):
        t.send("palabra " * 12 + f"#{i}")
        assert f"#{i}" in t.text, t.text                   # what's being written is always on screen
        assert "#" in t.screen.display[t.screen.cursor.y]
        t.tab(i)
    t.send("\x1b"); t.quit()
    assert len(answers(tmp_path)) == len(c.IDS)


def test_signing(tmp_path):
    t = Term(tmp_path)
    for _ in range(20): t.send("\x1bOB")
    t.send("\r"); t.send("\r"); assert "signature" in t.text      # no name, no signature
    assert t.screen.display[t.screen.cursor.y][t.screen.cursor.x - 2] == "✕"
    t.send("Ana"); assert c.script("Ana") in t.text; print(t.text)
    t.send("\r"); assert "Congratulations" in t.text and answers(tmp_path)[c.SIGNED] == date.today().isoformat()
    t.send("\r"); assert f"Date: {date.today().day} " in t.text
    t.send("x"); assert "Date:" in t.text and f"Date: {date.today().day}" not in t.text
    t.send("\x1b"); t.quit()
    assert answers(tmp_path) == {c.SIGN: "Anax", c.SIGNED: ""}


@pytest.mark.parametrize("back", ["\x1b[Z", "\x1b[9;2u", "\x1b[27;2;9~"])
def test_shift_tab_goes_back(tmp_path, back):
    t = Term(tmp_path); t.send("\x1bOB"); t.open(); t.send("\t"); t.send("\t"); assert "3 of 8" in t.text
    t.send(back); assert "2 of 8" in t.text
    t.send(back); t.send(back); assert "Going through your calendar" in t.text and "of 8" not in t.text
    t.send("\x1b"); t.quit()


def test_boxes_grow(tmp_path):
    t = Term(tmp_path); t.send("\x1bOB" * 2); t.open()
    tall = lambda: sum("┃" in l for l in t.screen.display)
    before = tall(); t.send("a long answer " * 30 + "end"); assert tall() > before and "end" in t.text
    t.send("\x1b"); t.quit()


def test_opening(tmp_path):
    t = Term(tmp_path, 100, 44, welcomed=False); t.send("\r"); assert "⏎ or scroll next" in t.text
    t.send("\r"); t.send("\r"); assert c.WELCOME[0][0] in t.text and c.WELCOME[1][0] not in t.text
    for _ in range(4): t.send("\r")                        # two more questions: each comes in, and all at once
    flat = " ".join(t.text.split())
    assert all(x in flat for head, paras in c.WELCOME for x in (head, *paras))
    t.send("\r"); time.sleep(0.8); t.read(); assert c.READY[0] in t.text and c.READY[1] not in t.text
    t.send("\r"); t.send("\r"); assert "skip the breaths" in t.text
    t.send("\r"); assert "skip the breaths" not in t.text
    t.send("\r"); t.send("\r"); time.sleep(0.8); t.read(); assert c.READY[-1] in t.text
    t.send("\r"); assert "Overview" in t.text; t.quit()
    assert json.loads((tmp_path / "config.json").read_text()) == {"welcomed": True}


def test_welcome_scrolls_in_a_small_window(tmp_path):
    t = Term(tmp_path, 44, 12, welcomed=False); t.send("\r"); t.send("\r"); t.send("\r"); assert "⏎ or scroll more" in t.text
    for _ in range(40):
        if "comfortable with." in t.text: break
        t.send("\r")
    assert "comfortable with." in t.text and "⏎ or scroll next" in t.text
    t.send("\r"); time.sleep(0.8); t.read(); assert "Arrive." in t.text
    t.send("\x1b"); assert "Overview" in t.text; t.quit()


def number(t):
    """The page number at the foot."""
    m = re.search("« (\\d+) »", t.text); return int(m[1]) if m else 1


def test_scrolling_turns_every_page_and_back(tmp_path):
    t = Term(tmp_path, 100, 44); assert number(t) == 4
    for _ in range(5): t.flick(-1)
    assert number(t) == 1                                  # the cover, and no further
    seen = [1]
    for _ in range(21): t.flick(1); seen.append(number(t))
    assert seen == list(range(1, 23)) and "signature" in t.text
    t.flick(1); assert number(t) == 22                     # the end
    back = []
    for _ in range(21): t.flick(-1); back.append(number(t))
    assert back == list(range(21, 0, -1)); t.quit()
    assert answers(tmp_path) == {}                         # opened, so it's in the archive, with nothing written


def test_scrolling_lands_in_the_first_box_and_saves(tmp_path):
    t = Term(tmp_path, 100, 44); t.send("\x1bOB"); t.open(); t.send("\t"); t.send("\t"); t.send("kept")
    t.flick(1); assert "1 of 6" in t.text
    t.flick(-1); assert "1 of 8" in t.text and "kept" in t.text
    t.quit(); assert answers(tmp_path) == {"areas.friends": "kept"}


def test_back_from_a_parts_first_page(tmp_path):
    t = Term(tmp_path, 100, 44); t.send("\x1bOB" * 12); t.send("\r"); assert number(t) == 16      # ⏎ opens the prompt itself
    t.flick(-1); assert number(t) == 15; t.flick(-1); assert number(t) == 14
    t.send("\x1b"); assert number(t) == 4; t.quit()


def test_links_open_and_nothing_else_is_clickable(tmp_path):
    fake = tmp_path / "bin"; fake.mkdir()
    for name in ("open", "xdg-open"):
        (fake / name).write_text(f'#!/bin/sh\necho "$1" >> "{tmp_path}/opened"\n'); (fake / name).chmod(0o755)
    t = Term(tmp_path, 100, 44, PATH=f"{fake}:{os.environ['PATH']}"); t.send("\x1bOB" * 20); t.send("\r"); t.send("\r")
    url = "https://yearcompass.com/gb"; y = next(y for y, l in enumerate(t.screen.display) if url in l); x = t.screen.display[y].index(url)
    before = t.text
    for col, row in ((x - 2, y), (x + len(url) + 1, y), (x, y - 1)): t.send(f"\x1b[<0;{col + 1};{row + 1}M\x1b[<0;{col + 1};{row + 1}m")
    assert not (tmp_path / "opened").exists() and t.text == before
    t.send(f"\x1b[<0;{x + 1};{y + 1}M\x1b[<0;{x + 1};{y + 1}m"); time.sleep(0.5)
    assert (tmp_path / "opened").read_text() == url + "\n"; t.quit()


def test_pasting(tmp_path):
    t = Term(tmp_path); t.send("\x1bOB"); t.open()
    t.send("\x1b[200~one\ttwo\rthree \x1b[31mé\x1b[201~!"); assert "1 of 8" in t.text      # a tab doesn't leave the box
    t.send("\x1b"); t.send("\x1b[B" * 20); t.send("\r"); t.send("\r"); t.send("\x1b[200~Ana\rB\r\x1b[201~")
    assert "signature" in t.text and f"Date: {date.today().day}" not in t.text            # and a new line doesn't sign
    t.quit(); assert answers(tmp_path) == {"areas.family": "one two\nthree [31mé!", c.SIGN: "Ana B"}


def test_ctrl_s_and_ctrl_z_do_nothing(tmp_path):
    t = Term(tmp_path); t.open(); t.send("a"); t.send("\x13\x1a\x1c"); t.send("b"); assert "ab" in t.text
    t.quit(); assert answers(tmp_path) == {"calendar.all": "ab"}


def test_a_vanished_terminal_ends_it(tmp_path):
    t = Term(tmp_path); t.open(); t.send("kept"); os.close(t.m)      # no signal this time
    assert t.p.wait(10) is not None and answers(tmp_path) == {"calendar.all": "kept"}


def test_the_terminal_is_put_back(tmp_path):
    t = Term(tmp_path); os.write(t.m, b"\x03"); out = b""
    while select.select([t.m], [], [], 0.5)[0]:
        try: got = os.read(t.m, 65536)
        except OSError: break
        if not got: break
        out += got
    assert all(x in out for x in (b"\x1b[?1000l", b"\x1b[?1006l", b"\x1b[?2004l", b"\x1b[0 q")) and t.p.wait(3) == 0


FULL = {"calendar.all": "one\ntwo", "triplets.love": "a <b>\nc", "word.all": "calm", c.SIGN: "Ana", c.SIGNED: "2025-12-30"}


def test_pages_are_the_booklets(tmp_path):
    assert [[c.SECTIONS[n][0] for n in dict.fromkeys(c.ASKS[i][1] for i in asks)] for asks in c.SHEETS if len({c.ASKS[i][1] for i in asks}) > 1] \
        == [["wins", "hard"], ["words", "book", "goodbye"], ["word", "wish"]]
    t = Term(tmp_path, 100, 44); t.send("\x1b[B" * 9); t.open(); print(t.text)
    assert "┏" in t.text and any(l.count("┌") == 2 for l in t.screen.display)            # the three words, side by side
    assert all(x in t.text for x in ("The book of my past year", "Goodbye to your last year", "Get some rest.", "https://yearcompass.com"))
    for word in ("one", "two", "three"): t.send(word); t.send("\t")
    t.send("\x1b"); t.send("\x1b[A" * 7); t.open(); assert sum("┏" in l or "┌" in l for l in t.screen.display) == 6   # bars
    t.quit(); md = c.markdown(2026, answers(tmp_path)); assert "- one\n- two\n- three" in md


def test_one_backup_a_year(home):
    c.save(2026, {"a": "1"}); c.save(2026, {"a": "2"}); c.save(2026, {"a": "3"}); copy = home / "backups" / "2026.json"
    assert json.loads(copy.read_text())["answers"] == {"a": "1"}
    os.utime(copy, (0, 0)); c.save(2026, {"a": "4"}); c.save(2026, {"a": "5"})      # another day
    assert os.listdir(home / "backups") == ["2026.json"] and json.loads(copy.read_text())["answers"] == {"a": "3"}


def test_formats(home):
    md, txt, web, data = (f[2](2025, FULL) for f in c.FORMATS.values())
    assert "- a <b>\n- c" in md and "one  \ntwo" in md and "Ana, 30 December 2025" in md
    assert "  • a <b>\n  • c" in txt and max(map(len, txt.split("\n"))) <= 76 and "\x1b" not in txt
    assert "<li>a &lt;b&gt;</li>" in web and "one<br>two" in web and "<b>" not in web
    got = json.loads(data); assert got["signed"] == "2025-12-30" and [x["answer"] for x in got["answers"]][:2] == ["one\ntwo", "a <b>\nc"]


def test_archive(tmp_path):
    d = tmp_path / "d"; d.mkdir(); (d / "2024.json").write_text(json.dumps({"closes": 2024, "answers": FULL}))
    (d / "2023.json").write_text("{oops"); (tmp_path / "Downloads").mkdir()
    t = Term(d, HOME=str(tmp_path)); t.open(); t.send("this year"); t.send("\x1b"); t.send("a")
    assert "Archive" in t.text and "signed 30 December 2025" in t.text and "can’t be read" in t.text
    t.send("\x1b[B" * 2); t.send("\r"); assert "left alone" in t.text
    t.send("\x1b[A"); t.send("e"); assert "Export 2024" in t.text
    for _ in range(2): t.send("\x1b[B" * 2); t.send("\r"); assert "Saved: ~/Downloads/YearCompass 2024" in t.text; t.send("e")
    assert sorted(os.listdir(tmp_path / "Downloads")) == ["YearCompass 2024 (2).html", "YearCompass 2024.html"]
    t.send("\x1b"); t.send("\r"); assert "Overview" in t.text and "2024 « | » 2025" in t.text
    assert "[read-only]" in t.text; t.open(); t.send("!\x7f\x1b[200~no\x1b[201~"); t.send("\x1b"); t.send("\x1b[B" * 20); t.open(); t.send("x\r"); t.quit()
    assert answers(d) == {"calendar.all": "this year"} and (d / "2023.json").read_text() == "{oops"
    assert len(json.loads((d / "2024.json").read_text())["answers"]) == len(FULL)


def test_lists_in_the_shell(tmp_path):
    d = tmp_path / "d"; d.mkdir(); (tmp_path / "Downloads").mkdir(); down, home = "\x1b[B", {"HOME": str(tmp_path)}
    for year in (2023, 2024): (d / f"{year}.json").write_text(json.dumps({"closes": year, "answers": FULL}))
    t = Term(d, args=("archive",), **home); assert "Open which year?" in t.text and "YearCompass" not in t.text
    assert "2023 « | » 2024  [read-only]" in t.text; t.send(down * 9); assert any(l.startswith("› 2023") for l in t.screen.display)
    t.send("\r"); time.sleep(0.3); t.read(); assert "Overview" in t.text and "[read-only]" in t.text; t.quit()
    t = Term(d, args=("archive",), **home); t.send("\x1b"); assert t.p.wait(3) == 0 and "Open which" not in t.text
    t = Term(d, args=("export",), **home); assert "Export which year?" in t.text
    t.send("\r"); assert "Export 2024 « | » 2025 as?" in t.text; t.send("\x1b"); assert "which year?" in t.text
    t.send(down + "\r"); t.send(down + "\r"); assert t.p.wait(3) == 0
    t = Term(d, args=("export", "2024"), **home); assert "as?" in t.text; t.send("\r"); assert t.p.wait(3) == 0
    t = Term(d, args=("html", "export"), **home); assert "which year?" in t.text; t.send("\r"); assert t.p.wait(3) == 0
    t = Term(d, args=("json", "2024", "export"), **home); assert t.p.wait(3) == 0
    assert sorted(os.listdir(tmp_path / "Downloads")) == ["YearCompass 2023.txt", "YearCompass 2024.html", "YearCompass 2024.json", "YearCompass 2024.md"]
    t = Term(d, args=("language",), **home); assert "Language" in t.text and "› English" in t.text
    t.send(down + "\r"); time.sleep(0.3); t.send("\x1b"); assert "Índex" in t.text and "El darrer any" in t.text; t.quit()
    t = Term(d, args=("language",), **home); assert "Llengua" in t.text and "› Català" in t.text; t.send("\x1b"); assert t.p.wait(3) == 0


def test_catalan(tmp_path):
    t = Term(tmp_path); t.open(); t.send("hola"); t.quit()
    def yc(*a): return subprocess.run([sys.executable, os.path.join(HERE, "compass.py"), *a], capture_output=True, text=True,
                                      env={**os.environ, "COMPASS_DIR": str(tmp_path)}, stdin=subprocess.DEVNULL).stdout
    assert yc("language") == "English\n" and yc("cat") == "Català\n" == yc("language") and "tria un any" in yc("help")
    assert "Revisant el teu calendari" in yc("export", "2026", "md") and "hola" in yc("export", "2026", "md")
    assert json.loads((tmp_path / "config.json").read_text()) == {"welcomed": True, "language": "ca"}
    (tmp_path / "2025.json").write_text(json.dumps({"closes": 2025, "answers": FULL})); assert "signat el 30 de desembre de 2025" in yc("archive")
    assert yc("eng") == "English\n" and "Going through your calendar" in yc("export", "2026", "md")


def test_everything_is_translated():
    import catalan
    texts = {x for part, secs in c.PAGES for x in (part, *(y for _, a, b, asks in secs for y in (a, b, *(q for _, q in asks))))}
    texts |= {*c.READY, *c.NOTES.values()} | {x for head, paras in c.WELCOME for x in (head, *paras)} | {x for b in c.CREDITS for x in b}
    calls = [n for n in ast.walk(ast.parse(open(os.path.join(HERE, "compass.py")).read())) if isinstance(n, ast.Call)]
    texts |= {n.args[0].value for n in calls if getattr(n.func, "id", "") == "tr" and isinstance(n.args[0], ast.Constant)}
    assert texts - {""} <= set(catalan.WORDS)
    assert all(a.count("{}") == b.count("{}") for a, b in catalan.WORDS.items())


def test_commands(tmp_path):
    def yc(*a): return subprocess.run([sys.executable, os.path.join(HERE, "compass.py"), *a], capture_output=True, text=True,
                                      env={**os.environ, "COMPASS_DIR": str(tmp_path)}, stdin=subprocess.DEVNULL)
    assert yc("help").returncode == 0 and "demo" not in yc("help").stdout
    assert yc("demo").returncode == 2 and yc("where", "2025").stdout.strip() == str(tmp_path / "2025.json")
    assert yc("archive").stdout == "Nothing written yet.\n" and yc("export", "2025").returncode == 1
    (tmp_path / "2025.json").write_text(json.dumps({"closes": 2025, "answers": FULL}))
    assert yc("archive").stdout == "2025 « | » 2026   signed 30 December 2025\n" and yc("html", "2025", "export").stdout == yc("export", "2025", "html").stdout
    for kind in c.FORMATS:
        out = tmp_path / f"out.{kind}"; assert yc("export", "2025", str(out)).returncode == 0
        assert out.read_text() == yc("export", "2025", kind).stdout and "calm" in out.read_text()
        assert yc("export", "2025", str(out)).returncode == 1       # never over one that's there
    assert yc("export", "2025", "pdf").returncode == 2
    (tmp_path / "2025.json").write_text("{oops"); got = yc("export", "2025")
    assert got.returncode == 1 and "left alone" in got.stderr and (tmp_path / "2025.json").read_text() == "{oops"


def test_the_whole_logo_gets_painted():
    when = c.strokes(); assert c.painted(when, 1) == c.LOGO
    assert set("".join(c.painted(when, -1))) == {"\u2800"}


@pytest.mark.parametrize("clicks", [0, 2, 4, 9])
def test_ctrl_c_quits_the_opening(tmp_path, clicks):
    t = Term(tmp_path, welcomed=False)
    for _ in range(clicks): t.send("\r")
    t.send("q"); assert t.p.poll() is None; t.quit()
