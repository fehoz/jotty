#!/usr/bin/env python3
"""jotty - a quick notes pad with several notes, autosave and search."""
import json
import os
import sys
import time
import tkinter as tk
from tkinter import messagebox

NAME = "jotty"
AUTOSAVE_MS = 1500


def config_dir():
    if sys.platform.startswith("win"):
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, NAME)
    os.makedirs(path, exist_ok=True)
    return path


class Jotty:
    def __init__(self, root):
        self.root = root
        root.title("jotty")
        root.geometry("720x460")
        root.minsize(520, 320)
        root.protocol("WM_DELETE_WINDOW", self.quit)
        self.notes = self.load()
        self.current = None  # note id
        self.dirty = False
        self.visible = []  # ids shown in the list

        left = tk.Frame(root)
        left.pack(side="left", fill="y", padx=(10, 4), pady=10)
        self.query = tk.StringVar()
        self.query.trace_add("write", lambda *a: self.fill_list())
        tk.Label(left, text="Search (Ctrl+F)").pack(anchor="w")
        self.search = tk.Entry(left, textvariable=self.query, width=26)
        self.search.pack(fill="x")
        self.lb = tk.Listbox(left, width=28, exportselection=False, activestyle="none")
        self.lb.pack(fill="both", expand=True, pady=6)
        self.lb.bind("<<ListboxSelect>>", self.on_pick)
        row = tk.Frame(left)
        row.pack(fill="x")
        tk.Button(row, text="New (Ctrl+N)", command=self.new_note).pack(side="left")
        tk.Button(row, text="Delete (Ctrl+D)", command=self.delete_note).pack(side="left", padx=4)

        right = tk.Frame(root)
        right.pack(side="right", fill="both", expand=True, padx=(4, 10), pady=10)
        self.text = tk.Text(right, wrap="word", undo=True, font=("Helvetica", 13))
        sb = tk.Scrollbar(right, command=self.text.yview)
        self.text.config(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.text.pack(fill="both", expand=True)
        self.text.bind("<<Modified>>", self.on_modified)
        self.status = tk.StringVar(value="Ready")
        tk.Label(root, textvariable=self.status, fg="#666", anchor="w").place(relx=0.0, rely=1.0, anchor="sw", x=12, y=-1)

        root.bind("<Control-n>", lambda e: self.new_note())
        root.bind("<Control-d>", lambda e: self.delete_note())
        root.bind("<Control-s>", lambda e: self.flush(True))
        root.bind("<Control-f>", lambda e: (self.search.focus_set(), self.search.select_range(0, "end")))
        root.bind("<Escape>", lambda e: (self.query.set(""), self.text.focus_set()))
        root.bind("<Control-q>", lambda e: self.quit())
        self.fill_list()
        if self.visible:
            self.select(self.visible[0])
        else:
            self.new_note()
        self.autosave()

    def title_of(self, note):
        first = note["text"].strip().split("\n", 1)[0].strip()
        return (first[:30] or "(empty note)")

    def fill_list(self):
        q = self.query.get().strip().lower()
        ordered = sorted(self.notes.values(), key=lambda n: n["updated"], reverse=True)
        self.visible = [n["id"] for n in ordered if not q or q in n["text"].lower()]
        self.lb.delete(0, "end")
        for nid in self.visible:
            self.lb.insert("end", self.title_of(self.notes[nid]))
        if self.current in self.visible:
            i = self.visible.index(self.current)
            self.lb.selection_set(i)
        self.status.set("%d of %d notes" % (len(self.visible), len(self.notes)))

    def on_pick(self, _e):
        sel = self.lb.curselection()
        if sel:
            self.select(self.visible[sel[0]])

    def select(self, nid):
        self.flush()
        self.current = nid
        self.text.delete("1.0", "end")
        self.text.insert("1.0", self.notes[nid]["text"])
        self.text.edit_reset()
        self.text.edit_modified(False)
        self.dirty = False
        if nid in self.visible:
            self.lb.selection_clear(0, "end")
            self.lb.selection_set(self.visible.index(nid))

    def on_modified(self, _e):
        if self.text.edit_modified():
            self.dirty = True
            self.text.edit_modified(False)

    def flush(self, announce=False):
        if self.current in self.notes and self.dirty:
            note = self.notes[self.current]
            note["text"] = self.text.get("1.0", "end-1c")
            note["updated"] = time.time()
            self.dirty = False
            self.save()
            self.fill_list()
            if announce:
                self.status.set("Saved")
        elif announce:
            self.status.set("Nothing to save")

    def autosave(self):
        self.flush()
        self.root.after(AUTOSAVE_MS, self.autosave)

    def new_note(self):
        self.flush()
        nid = str(int(time.time() * 1000))
        self.notes[nid] = {"id": nid, "text": "", "updated": time.time()}
        self.query.set("")
        self.fill_list()
        self.select(nid)
        self.text.focus_set()

    def delete_note(self):
        if self.current not in self.notes:
            return
        if self.notes[self.current]["text"].strip() or self.dirty:
            if not messagebox.askyesno("jotty", "Delete this note?"):
                return
        del self.notes[self.current]
        self.current = None
        self.dirty = False
        self.save()
        self.fill_list()
        if self.visible:
            self.select(self.visible[0])
        else:
            self.text.delete("1.0", "end")
            self.new_note()

    def path(self):
        return os.path.join(config_dir(), "notes.json")

    def load(self):
        try:
            with open(self.path(), "r", encoding="utf-8") as fh:
                data = json.load(fh)
            notes = {}
            for n in data.get("notes", []):
                nid = str(n["id"])
                notes[nid] = {"id": nid, "text": str(n.get("text", "")),
                              "updated": float(n.get("updated", 0))}
            return notes
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            return {}

    def save(self):
        keep = [n for n in self.notes.values() if n["text"].strip()]
        try:
            with open(self.path(), "w", encoding="utf-8") as fh:
                json.dump({"notes": keep}, fh, indent=2)
        except OSError:
            self.status.set("Could not write notes file")

    def quit(self):
        self.flush()
        self.root.destroy()


def main(_autoclose_ms=None):
    root = tk.Tk()
    Jotty(root)
    if _autoclose_ms:
        root.after(_autoclose_ms, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    main()
