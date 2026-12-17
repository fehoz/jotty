# jotty
Quick notes, no files to name. jotty is a desktop scratch pad: a list of notes on the left, a plain text editor on the right, a search box above the list, and everything saved as you type.

## Read this first

Jotty is for the small stuff: a phone number someone read out, three lines from a meeting, the command you keep forgetting, a draft sentence. It is not a document editor, has no formatting, no folders, no sync. If a note is worth keeping long-term, copy it somewhere permanent.

## Run it

Needs Python 3.8+ and tkinter, nothing else.

    python3 app.py

Release bundle users: `python3 jotty.pyz`.

## How it behaves

### Notes appear on their own

There is no Save-As. Press Ctrl+N and a blank note opens with the cursor in it. Start typing. The first line becomes the title in the list (cut to 30 characters), so write something recognisable up there. Notes are sorted with the most recently edited at the top.

### Autosave

Changes are noticed continuously and written to disk about every one and a half seconds, and again when you switch notes or close the window. Ctrl+S forces an immediate save and says "Saved" in the status line. Notes that are completely empty are not stored, so opening a blank note and walking away leaves no clutter.

### Search

Type in the box above the list. Matching is a case-insensitive substring test against the whole text of every note, not just the titles, and the list narrows as you type. The status line reads for example `2 of 14 notes`. Esc clears the search and returns focus to the editor. Ctrl+F jumps to the search box and highlights what was there.

### Delete

Ctrl+D asks for confirmation unless the note is empty. There is no trash can and no undo for deleted notes, so think before you confirm. Inside a note, Ctrl+Z undoes your typing as usual (the undo history is cleared when you switch to a different note).

## Keys

- Ctrl+N : new note
- Ctrl+D : delete the current note
- Ctrl+S : save now
- Ctrl+F : go to search
- Esc : clear the search and return to the text
- Ctrl+Q : quit (saves first)

## Where your notes live

All notes sit in a single JSON file:

- Linux, macOS: `~/.config/jotty/notes.json`
- Windows: `%APPDATA%\jotty\notes.json`

Each entry has an id, the text and a last-edited timestamp. The file is pretty-printed, so you can read it, grep it or back it up with any tool. Close the app before editing it by hand, since jotty rewrites the entire file on every save.

Notes are not encrypted. Anyone who can read your home folder can read them.

## A typical session

You press Ctrl+N during a call and type "Call with Dana" on the first line, then the details below. Ten minutes later a different thought arrives; Ctrl+N again, a second note. The list shows both, the newest on top. Later you remember Dana's deadline but not which note it was in: type "deadline" in the search box, and only notes containing the word remain. Click the one you want, read it, press Esc, and carry on.

## Tips

- Put the searchable keyword in the first line if you can, because that line is the only part you see in the list.
- Keep one topic per note. Short notes are easier to find than a single long one.
- Use a consistent prefix, such as "ideas:" or "buy:", so a search for it pulls the whole group.
- If you want a rough backup, copy `notes.json` somewhere once a week; it is small.

## Technical notes

jotty is a single Python file using the standard library. The editor is a tkinter Text widget with its built-in undo stack. Change detection uses the widget's modified flag. A background timer fires every 1.5 seconds and writes only if something changed, so an idle app does no disk work. Note ids are the millisecond timestamp at creation, which keeps them unique in practice. Loading is tolerant: entries missing fields get empty defaults, and entries that are not usable are skipped.

## Limits worth admitting

1. One window, one note at a time; no tabs or split view.
2. Plain text only: no bold, no lists, no markdown preview.
3. Search is simple substring matching; there is no ranking, no regular expressions and no highlighting of the hit inside the note.
4. A large collection (thousands of long notes) will make each save slower, as the whole file is rewritten.
5. Two running copies will overwrite each other's work. Use one.
6. No import or export beyond the JSON file itself.
7. If the file cannot be written, the status line says so, and notes live only until you close the window.

## FAQ

**My note vanished from the list.** If a search is active, notes not matching it are hidden. Press Esc.

**I changed the first line and the order jumped.** The list sorts on last edit time and titles come from the first line, so changing either moves the note.

**Where did my blank note go?** Empty notes are discarded on save.

**Can I paste from the web?** Yes, text only. Images and rich formatting are dropped by the text widget.

**How do I move to another computer?** Copy `notes.json` into the same folder on the other machine.

## Later, maybe

- Pin a note to the top.
- Export every note to a folder of .txt files.
- Highlight search hits inside the editor.
- Optional dark theme.

## Licence

MIT, see LICENSE.
