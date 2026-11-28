# Thunderbird like Apple's Mail

A look for Thunderbird that follows Mail on macOS 26, in light and dark, for Windows, macOS and Linux.
Taken out of [mbp115-linux](https://github.com/AlexG-78/mbp115-linux), where it is the `mail` step.

![Light](screenshots/light.png)
![Dark](screenshots/dark.png)

- Grey sidebar, a plain message list with blue unread dots, rounded selection, traffic-light window buttons
- Toolbar in capsules with line icons: New | Reply, Reply All, Forward | Archive, Delete, Junk | Move | Flag
- One Inbox for all accounts, three columns, the message header as a card
- Compose window, contacts, calendar, every dialog, popup and settings page in the same look
- Add-on *Mail Quick Actions*: quick actions on the message under the pointer, ⌫ deletes in the list, pinch to
  zoom, conversations, contact pictures or initials, two-line previews. Nothing is loaded from the internet.

## Install

Needs Thunderbird 128 or newer and Python 3. Download or clone this repository, **quit Thunderbird**, then:

```
python install.py
```

(`py install.py` on Windows, `python3 install.py` on Linux and macOS.) It lists the changes, asks, and applies them
to the default profile; `--profile DIR` names another one. Start Thunderbird and turn the add-on on once:
app menu > Add-ons and Themes > Extensions > Mail Quick Actions.

Remove it again with `python install.py remove`: the settings from before come back, settings you changed since are
kept. After an update of this repository, run `python install.py` again.

**Light or dark:** app menu > Add-ons and Themes > Themes > *Light* or *Dark*; *System theme — auto* follows the
desktop. The look is not one of the themes in that list (a Thunderbird theme can only change colours, not the layout):
it lives in the profile's `userChrome.css` and follows whichever of them is chosen.

**Another theme before:** rules of an older userChrome.css theme (FluentBird and the like) or your own rules would mix
with the look, for example its see-through window. The installer sets them aside in
`chrome/userChrome.before-mail-look.css` (and `userContent.before-mail-look.css`), which Thunderbird does not load;
`remove` puts them back. `--keep-css` leaves them where they are.

**Contact pictures** come from the address book (a contact's photo), else the initials, as in Mail; nothing is
fetched from the internet.

## What it changes in the profile

| Where | What |
|---|---|
| `chrome/userChrome.css`, `chrome/userContent.css` | a marked block (`mbp115-mail begin` … `end`); other rules are set aside in `chrome/*.before-mail-look.css` |
| `prefs.js` | the settings in [prefs.js](prefs.js) |
| `xulstore.json` | the layout in [xulstore.json](xulstore.json): toolbar, sidebar, message header |
| `extensions/` | the add-on in [addon/](addon/) as an .xpi |
| `mail-look.backup.json` | the values from before, for `remove` |
| `~/snap/thunderbird/<revision>/.config/user-dirs.dirs` | Linux snap only: the snap's Downloads is its own folder, read-only, so its temporary files (opened attachments) no longer land in `Downloads/thunderbird.tmp` |

## Platforms

- **Windows** (tested with Thunderbird 160): the window buttons move to the left, Close first, as on a Mac. Windows
  with a title bar of their own (compose, a message in its own window) keep Windows' buttons.
- **Linux** (headless tests with Thunderbird 140 ESR and 161, the snap): the window buttons follow the desktop's
  button layout. With the snap, its temporary folder leaves Downloads (see the table). The other desktop parts (dock
  icon, GTK title bars) stay in [mbp115-linux](https://github.com/AlexG-78/mbp115-linux).
- **macOS**: not tested.

## Tests

- `python test/test_install.py` - install, set aside other rules, change, install again, remove on a made-up profile;
  on Linux the snap's temporary folder in a made-up home
- `python test/shot.py out.png [--dark]` - a screenshot of a headless Thunderbird with made-up mails and the look
- `test/run.sh`, `test/survey.sh` - the same in a headless GNOME Shell (Linux, Thunderbird snap)

## License

MIT, see [LICENSE](LICENSE). Not affiliated with Apple or Mozilla.
