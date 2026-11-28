#!/usr/bin/env python3
"""Sandbox test for install.py: a made-up profile with the user's own settings and userChrome.css; install (the own
rules are set aside), a later change by the user, install again, remove (they come back); on Linux the snap's
temporary folder in a made-up home. Changes nothing outside its temporary directories.   python test/test_install.py"""
import json
import os
import subprocess
import sys
import tempfile

INST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "install.py")
DOC = "chrome://messenger/content/messenger.xhtml"
OWN = '/* my own rule */\n#folderPane { color: red; }'   # no newline at the end


def run(p, *args, env=None):
    return subprocess.run([sys.executable, "-I", INST, *args, "--profile", p], capture_output=True, text=True,
                          stdin=subprocess.DEVNULL, env=env)


def text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


with tempfile.TemporaryDirectory() as p:
    chrome = f"{p}/chrome/userChrome.css"
    os.mkdir(f"{p}/chrome")
    with open(f"{p}/prefs.js", "w", encoding="utf-8") as f:
        f.write('// Mozilla User Preferences\nuser_pref("mail.threadpane.cardsview.rowcount", 2);\n'
                'user_pref("mail.identity.id1.fullName", "A \\"quoted\\" name");\n')
    with open(f"{p}/xulstore.json", "w", encoding="utf-8") as f:
        json.dump({DOC: {"folderTree": {"mode": "all", "compact": "true"}, "messengerWindow": {"width": "900"}}}, f)
    with open(chrome, "w", encoding="utf-8") as f:
        f.write(OWN)
    xul = lambda i, a: json.loads(text(f"{p}/xulstore.json"))[DOC].get(i, {}).get(a)

    assert run(p, "status").returncode == 1, "status before: not applied"
    assert run(p).returncode == 3 and "mbp115-mail" not in text(chrome), "no terminal, no --yes: nothing changed"
    r = run(p, "--yes")
    assert r.returncode == 0, r.stdout + r.stderr
    assert run(p, "status").returncode == 0, "status after install"
    prefs = text(f"{p}/prefs.js")
    assert 'user_pref("mail.threadpane.cardsview.rowcount", 3);' in prefs and 'A \\"quoted\\" name' in prefs
    assert xul("folderTree", "mode") == "smart" and xul("folderTree", "compact") == "true" and xul("messengerWindow", "width") == "900"
    aside = f"{p}/chrome/userChrome.before-mail-look.css"
    assert text(chrome).startswith("/* mbp115-mail begin */\n") and text(aside) == OWN, "other rules are set aside"
    assert os.path.exists(f"{p}/chrome/userContent.css") and os.path.exists(f"{p}/extensions/mbp115-quick-actions@alexg-78.xpi")

    # the user changes a setting afterwards: a second install leaves it, remove keeps it
    with open(f"{p}/prefs.js", "w", encoding="utf-8") as f:
        f.write(prefs.replace('"mail.pane_config.dynamic", 2', '"mail.pane_config.dynamic", 1'))
    assert run(p, "--yes").returncode == 0 and '"mail.pane_config.dynamic", 1' in text(f"{p}/prefs.js")
    assert text(chrome).count("mbp115-mail begin") == 1, "one block after a second install"
    # a rule the user adds later is set aside too, after the first; --keep-css leaves it
    with open(chrome, "a", encoding="utf-8") as f:
        f.write("#later { color: blue; }\n")
    r = run(p, "--yes", "--keep-css")
    assert r.returncode == 0 and "already" in r.stdout and "#later" in text(chrome), r.stdout
    r = run(p, "--yes")
    assert r.returncode == 0 and "Other rules: 1 line in chrome/userChrome.css" in r.stdout, r.stdout
    assert "#later" not in text(chrome) and text(aside) == OWN + "\n#later { color: blue; }\n"

    assert run(p, "remove").returncode == 0
    prefs = text(f"{p}/prefs.js")
    assert 'user_pref("mail.threadpane.cardsview.rowcount", 2);' in prefs and '"mail.pane_config.dynamic", 1' in prefs
    assert "mail.openMessageBehavior" not in prefs, "a setting that was not there before is gone again"
    assert xul("folderTree", "mode") == "all" and xul("spacesToolbar", "hidden") is None
    assert text(chrome) == OWN + "\n#later { color: blue; }\n" and not os.path.exists(aside), "the rules come back"
    assert not os.path.exists(f"{p}/chrome/userContent.css")
    assert not os.path.exists(f"{p}/extensions/mbp115-quick-actions@alexg-78.xpi") and not os.path.exists(f"{p}/mail-look.backup.json")

# the Linux snap: its temporary folder leaves Downloads (a made-up home: the snap's per-revision user-dirs.dirs)
if sys.platform.startswith("linux"):
    with tempfile.TemporaryDirectory() as home:
        snap = f"{home}/snap/thunderbird"
        p = f"{snap}/common/.thunderbird/x.default"
        os.makedirs(p)
        os.makedirs(f"{home}/.config")
        os.makedirs(f"{home}/Downloads/thunderbird.tmp")
        for name in ("Downloads/thunderbird.tmp/temp", "Downloads/keep"):
            open(f"{home}/{name}", "w").close()
        with open(f"{p}/prefs.js", "w", encoding="utf-8") as f:
            f.write("// Mozilla User Preferences\n")
        real = '# written by xdg-user-dirs-update\nXDG_DESKTOP_DIR="$HOME/Desktop"\nXDG_DOWNLOAD_DIR="$HOME/Downloads"\n'
        with open(f"{home}/.config/user-dirs.dirs", "w", encoding="utf-8") as f:
            f.write(real)
        copy = real.replace('="$HOME', f'="{home}')   # the launcher's copy, $HOME written out
        revs = [f"{snap}/{r}/.config/user-dirs.dirs" for r in ("1138", "1346")]   # an update leaves two revisions
        for r in revs:
            os.makedirs(os.path.dirname(r))
            with open(r, "w", encoding="utf-8") as f:
                f.write(copy)
        os.symlink("1138", f"{snap}/current")
        env = dict(os.environ, HOME=home, XDG_CONFIG_HOME=f"{home}/.config")
        r = run(p, "--yes", env=env)
        assert r.returncode == 0 and "temporary files" in r.stdout, r.stdout + r.stderr
        line = f'XDG_DOWNLOAD_DIR="{home}/snap/thunderbird/common"'
        for rev in revs:
            assert line in text(rev).splitlines() and "Desktop" in text(rev) and not os.access(rev, os.W_OK), rev
        assert not os.path.exists(f"{home}/Downloads/thunderbird.tmp") and os.path.exists(f"{home}/Downloads/keep")
        assert run(p, "status", env=env).returncode == 0
        assert run(p, "remove", env=env).returncode == 0
        for rev in revs:
            assert text(rev) == copy and os.access(rev, os.W_OK), "the snap's Downloads is the real one again"
print("ok")
