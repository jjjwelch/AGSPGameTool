"""The converter's window: Games / Controls / Convert tabs, light or dark."""
import os, sys, threading, webbrowser
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import controls, hdpacks

LIGHT = dict(bg='#f3f3f3', fg='#1a1a1a', field='#ffffff', border='#c4c4c4', accent='#2b6cb0', accent_fg='#ffffff',
             sel='#d6e6f8', muted='#5f5f5f', link='#0645ad', btn='#e4e4e4', btn_hot='#d5d5d5', tab='#e4e4e4', mark='#d93025')
DARK = dict(bg='#1f2023', fg='#e8eaed', field='#2a2c30', border='#4a4d52', accent='#4c8dd6', accent_fg='#ffffff',
            sel='#2f4565', muted='#a3a7ad', link='#8ab4f8', btn='#33363b', btn_hot='#3f4349', tab='#2a2c30', mark='#f28b82')

ROM_FILES = [("N64 ROM", "*.z64 *.n64 *.v64 *.rom"), ("All files", "*.*")]

def system_prefers_dark():
    try:
        import winreg
        k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")
        return winreg.QueryValueEx(k, "AppsUseLightTheme")[0] == 0
    except Exception:
        return False

def run(C):
    """C: the convert module (GAMES, LINKS, run_jobs, settings and joymap helpers)."""
    S = C.load_settings()
    root = tk.Tk()
    root.title("AGSP Game Tool")
    root.geometry("1200x900"); root.minsize(1180, 800)
    data = C.DATA
    try:                                                   # the window icon: drop your own icon.ico / icon.png into app\data to replace it
        ico = os.path.join(data, 'icon.ico'); png = os.path.join(data, 'icon.png')
        if os.name == 'nt' and os.path.exists(ico): root.iconbitmap(ico)
        elif os.path.exists(png):
            _icon = tk.PhotoImage(file=png); root.iconphoto(True, _icon)
    except Exception: pass

    dark = tk.BooleanVar(value=S.get('dark', system_prefers_dark()))
    style = ttk.Style(root)
    style.theme_use('clam')
    themed = []                                            # callbacks that recolour the plain tk widgets
    P = {}                                                 # current palette

    def apply_theme():
        p = DARK if dark.get() else LIGHT
        P.clear(); P.update(p)
        root.configure(bg=p['bg'])
        style.configure('.', background=p['bg'], foreground=p['fg'], fieldbackground=p['field'], bordercolor=p['border'],
                        lightcolor=p['bg'], darkcolor=p['bg'], troughcolor=p['field'], focuscolor=p['accent'], font=('Segoe UI', 9))
        style.configure('TFrame', background=p['bg'])
        style.configure('TLabel', background=p['bg'], foreground=p['fg'])
        style.configure('Muted.TLabel', background=p['bg'], foreground=p['muted'])
        style.configure('Head.TLabel', background=p['bg'], foreground=p['fg'], font=('Segoe UI', 10, 'bold'))
        style.configure('TButton', background=p['btn'], foreground=p['fg'], bordercolor=p['border'], padding=(10, 4))
        style.map('TButton', background=[('active', p['btn_hot']), ('disabled', p['bg'])], foreground=[('disabled', p['muted'])])
        style.configure('Accent.TButton', background=p['accent'], foreground=p['accent_fg'], bordercolor=p['accent'], padding=(18, 6), font=('Segoe UI', 10, 'bold'))
        style.configure('Chip.TButton', background=p['btn'], padding=(3, 3)); style.map('Chip.TButton', background=[('active', p['btn_hot'])])
        style.configure('Chip.Accent.TButton', background=p['accent'], foreground=p['accent_fg'], padding=(3, 3)); style.map('Chip.Accent.TButton', background=[('active', p['accent'])])
        style.map('Accent.TButton', background=[('active', p['accent']), ('disabled', p['btn'])], foreground=[('disabled', p['muted'])])
        style.configure('TEntry', fieldbackground=p['field'], foreground=p['fg'], insertcolor=p['fg'], bordercolor=p['border'])
        style.configure('TCombobox', fieldbackground=p['field'], background=p['btn'], foreground=p['fg'], arrowcolor=p['fg'], bordercolor=p['border'])
        style.map('TCombobox', fieldbackground=[('readonly', p['field'])], foreground=[('readonly', p['fg'])], selectbackground=[('readonly', p['field'])], selectforeground=[('readonly', p['fg'])])
        style.configure('TSpinbox', fieldbackground=p['field'], background=p['btn'], foreground=p['fg'], arrowcolor=p['fg'], bordercolor=p['border'], insertcolor=p['fg'])
        style.configure('TCheckbutton', background=p['bg'], foreground=p['fg'], indicatorbackground=p['field'], indicatorforeground=p['fg'])
        style.map('TCheckbutton', background=[('active', p['bg'])], indicatorbackground=[('selected', p['accent']), ('active', p['field'])])
        style.configure('TRadiobutton', background=p['bg'], foreground=p['fg'], indicatorbackground=p['field'])
        style.map('TRadiobutton', background=[('active', p['bg'])], indicatorbackground=[('selected', p['accent']), ('active', p['field'])])
        style.configure('TNotebook', background=p['bg'], bordercolor=p['border'], tabmargins=(8, 6, 8, 0))
        style.configure('TNotebook.Tab', background=p['tab'], foreground=p['muted'], padding=(18, 6), bordercolor=p['border'], font=('Segoe UI', 10))
        style.map('TNotebook.Tab', background=[('selected', p['bg'])], foreground=[('selected', p['fg'])])
        style.configure('TScrollbar', background=p['btn'], troughcolor=p['field'], bordercolor=p['border'], arrowcolor=p['fg'])
        style.configure('TLabelframe', background=p['bg'], bordercolor=p['border'])
        style.configure('TLabelframe.Label', background=p['bg'], foreground=p['fg'], font=('Segoe UI', 9, 'bold'))
        root.option_add('*TCombobox*Listbox.background', p['field'])
        root.option_add('*TCombobox*Listbox.foreground', p['fg'])
        root.option_add('*TCombobox*Listbox.selectBackground', p['accent'])
        root.option_add('*TCombobox*Listbox.selectForeground', p['accent_fg'])
        for cb in themed: cb()
        try:                                               # dark title bar on Windows 10/11
            if os.name == 'nt':
                import ctypes
                root.update_idletasks()
                hwnd = ctypes.windll.user32.GetParent(root.winfo_id())
                v = ctypes.c_int(1 if dark.get() else 0)
                ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(v), 4)
        except Exception: pass

    pad = dict(padx=8, pady=4)
    nb = ttk.Notebook(root)
    nb.pack(fill='both', expand=True, padx=6, pady=(6, 6))
    games_tab, controls_tab, convert_tab = ttk.Frame(nb), ttk.Frame(nb), ttk.Frame(nb)
    nb.add(games_tab, text="Games"); nb.add(controls_tab, text="Controls"); nb.add(convert_tab, text="Convert")
    mode = ttk.Checkbutton(root, text="Dark mode", variable=dark, command=lambda: (apply_theme(), persist()))
    mode.place(relx=1.0, x=-14, y=12, anchor='ne')

    def tk_text(parent, **kw):
        t = tk.Text(parent, relief='flat', borderwidth=1, highlightthickness=1, **kw)
        def th(): t.configure(bg=P['field'], fg=P['fg'], insertbackground=P['fg'], highlightbackground=P['border'], highlightcolor=P['accent'], selectbackground=P['accent'])
        themed.append(th); return t

    # ------------------------------------------------------------------ Games
    vars_ = {k: tk.StringVar(value=S.get('roms', {}).get(k, '')) for k in C.GAMES}
    out = tk.StringVar(value=S.get('out') or os.path.join(os.path.expanduser('~'), 'Desktop', 'ConsoleSD'))
    labels = {'sm64': 'Super Mario 64 (US) ROM', 'ssb': 'Super Smash Bros. (US) ROM', 'dkr': 'Diddy Kong Racing (US, v1.0 or v1.1) ROM', 'remix': 'Smash Remix: your Super Smash Bros. (US) ROM',
              'bk': 'Banjo-Kazooie (US, Rev 1) ROM', 'mk64': 'Mario Kart 64 (US, v1.0) ROM', 'oot': 'Legend of Zelda Ocarina of Time (US, Rev 2 / 1.2) ROM', 'doom64': 'Doom 64 (US, v1.0 or v1.1) ROM', 'mm': "Legend of Zelda Majora's Mask (US, 1.0) ROM", 'sf64': 'Star Fox 64 (US, v1.1) ROM', 'ge': 'GoldenEye 007 (US) ROM'}
    ttk.Label(games_tab, text="Pick your own ROM for each game you want (leave a row empty to skip it).", style='Head.TLabel').grid(row=0, column=0, columnspan=3, sticky='w', **pad)
    ttk.Label(games_tab, text="HD textures", style='Head.TLabel').grid(row=0, column=3, columnspan=2, sticky='w', **pad)
    # HD textures, game by game: whether, and from where ('' the pack's own page, else a zip file, a folder or a ready *hd.dat)
    hd_on = {k: tk.BooleanVar(value=bool(S.get('hd', {}).get(k))) for k in hdpacks.PACKS}
    hd_src = {k: S.get('hd_src', {}).get(k, '') for k in hdpacks.PACKS}
    hd_info = {k: tk.StringVar() for k in hdpacks.PACKS}
    hd_from = {}
    def hd_show():
        for k in hdpacks.PACKS:
            on = hd_on[k].get(); hd_info[k].set(hdpacks.describe(k, hd_src[k]) if on else ""); hd_from[k].configure(state='normal' if on else 'disabled')
    def hd_choose(k):
        """where the pack is -> whether something was chosen"""
        p = hdpacks.PACKS[k]; w = tk.Toplevel(root); w.title("HD textures: %s" % C.GAMES[k][0]); w.configure(bg=P['bg']); w.transient(root); w.resizable(False, False); w.geometry("+%d+%d" % (root.winfo_rootx() + 380, root.winfo_rooty() + 160))
        got = []
        def done(v): hd_src[k] = v; got.append(v); w.destroy()
        def a_file():
            f = filedialog.askopenfilename(parent=w, title="The texture pack's file", filetypes=[("Texture pack (.zip) or a ready *hd.dat", "*.zip *.dat"), ("All files", "*.*")])
            if f: done(os.path.normpath(f))
        def a_folder():
            f = filedialog.askdirectory(parent=w, title="The texture pack's folder")
            if f: done(os.path.normpath(f))
        t = "%s%s. It isn't part of this program: it belongs to the people who drew it, and what is made of it is for your own use." % (p['name'][:1].upper() + p['name'][1:], " by " + p['by'])
        ttk.Label(w, text=t, wraplength=440, justify='left').pack(anchor='w', padx=14, pady=(14, 8))
        if p['page']:
            ttk.Button(w, text="Download it when I convert (about %s)" % hdpacks.size_text(p['mb']), command=lambda: done('')).pack(fill='x', padx=14, pady=3)
        ttk.Button(w, text="I have it: a .zip file, or a %s that is ready..." % p['file'], command=a_file).pack(fill='x', padx=14, pady=3)
        ttk.Button(w, text="I have it: an unpacked folder...", command=a_folder).pack(fill='x', padx=14, pady=3)
        if p['page']:
            lk = tk.Label(w, text=p['page'], cursor='hand2', font=('Segoe UI', 8, 'underline'), bg=P['bg'], fg=P['link']); lk.pack(anchor='w', padx=14, pady=(6, 0)); lk.bind('<Button-1>', lambda e: webbrowser.open(p['page']))
        ttk.Button(w, text="Cancel", command=w.destroy).pack(anchor='e', padx=14, pady=(8, 12))
        w.grab_set(); root.wait_window(w); return bool(got)
    def hd_toggle(k):
        if hd_on[k].get() and not hdpacks.PACKS[k]['page'] and not hd_src[k] and not hdpacks.kept(k, '') and not hd_choose(k): hd_on[k].set(False)
        hd_show(); persist()
    r = 1
    linkwidgets = []
    for k in C.GAMES:
        ttk.Label(games_tab, text=labels[k]).grid(row=r, column=0, sticky='w', **pad)
        ttk.Entry(games_tab, textvariable=vars_[k], width=58).grid(row=r, column=1, sticky='ew', **pad)
        ttk.Button(games_tab, text="Browse...", command=lambda k=k: vars_[k].set(filedialog.askopenfilename(filetypes=ROM_FILES) or vars_[k].get())).grid(row=r, column=2, **pad)
        if k in hdpacks.PACKS:
            ttk.Checkbutton(games_tab, text="HD textures", variable=hd_on[k], command=lambda k=k: hd_toggle(k)).grid(row=r, column=3, sticky='w', padx=(10, 4))
            hd_from[k] = ttk.Button(games_tab, text="Pack...", command=lambda k=k: (hd_choose(k), hd_show(), persist())); hd_from[k].grid(row=r, column=4, padx=(0, 8), pady=4)
            ttk.Label(games_tab, textvariable=hd_info[k], style='Muted.TLabel', wraplength=640, justify='right').grid(row=r + 1, column=1, columnspan=4, sticky='e', padx=(0, 10))
        else: ttk.Label(games_tab, text="(no pack)", style='Muted.TLabel').grid(row=r, column=3, sticky='w', padx=(10, 4))
        r += 1
        lk = tk.Label(games_tab, text=C.LINKS[k], cursor='hand2', font=('Segoe UI', 8, 'underline'))
        lk.grid(row=r, column=0, sticky='w', padx=8, pady=0)
        lk.bind('<Button-1>', lambda e, u=C.LINKS[k]: webbrowser.open(u))
        linkwidgets.append(lk); r += 1
    ttk.Label(games_tab, text="Output folder (SD card root)").grid(row=r, column=0, sticky='w', **pad)
    ttk.Entry(games_tab, textvariable=out, width=58).grid(row=r, column=1, sticky='ew', **pad)
    ttk.Button(games_tab, text="Browse...", command=lambda: out.set(filedialog.askdirectory() or out.get())).grid(row=r, column=2, **pad)
    games_tab.grid_columnconfigure(1, weight=1)
    themed.append(lambda: [w.configure(bg=P['bg'], fg=P['link']) for w in linkwidgets])
    ttk.Label(games_tab, text="Nothing is uploaded anywhere; everything runs on this PC. Only an HD texture pack is downloaded, if you tick it.  When your ROMs are chosen, go to the Convert tab.",
              style='Muted.TLabel').grid(row=r + 1, column=0, columnspan=5, sticky='w', padx=8, pady=(14, 4))

    # --------------------------------------------------------------- Controls
    # Every N64 button of a game can be put on any button of a pad: the choices are kept per game and per kind of pad
    # (the console's own pad, a PlayStation pad, any other standard pad) and written as buttons.txt next to the game.
    pads_saved = {k: v for k, v in S.get('pads', {}).items() if k in C.CONTROLS_GAMES and isinstance(v, dict)}
    spotnum = dict(S.get('spotnum', {}))                    # numbers the player typed for buttons no number is known for
    gnames = {C.GAMES[k][0]: k for k in C.CONTROLS_GAMES}
    game = tk.StringVar(value=S.get('ctl_game') if S.get('ctl_game') in gnames else C.GAMES[C.CONTROLS_GAMES[0]][0])
    pname = {controls.PAD[p]['name']: p for p in controls.PADS}
    pad_var = tk.StringVar(value=controls.PAD[S.get('ctl_pad2') if S.get('ctl_pad2') in controls.PAD else 'xbox']['name'])
    sel = tk.StringVar(value='a')
    status = tk.StringVar(value="Pick a game button on the left, then click the pad button that should press it.")
    stick_var = tk.StringVar()
    ctop = ttk.Frame(controls_tab); ctop.pack(fill='x', padx=8, pady=(10, 4))
    ttk.Label(ctop, text="Game").pack(side='left')
    gcb = ttk.Combobox(ctop, textvariable=game, values=list(gnames), state='readonly', width=22); gcb.pack(side='left', padx=(6, 18))
    ttk.Label(ctop, text="Pad").pack(side='left')
    ccb = ttk.Combobox(ctop, textvariable=pad_var, values=[controls.PAD[p]['name'] for p in controls.PADS], state='readonly', width=34); ccb.pack(side='left', padx=6)
    body = ttk.Frame(controls_tab); body.pack(fill='both', expand=True, padx=8, pady=4)
    left = ttk.Frame(body); left.pack(side='left', fill='y', padx=(0, 12))
    right = ttk.Frame(body); right.pack(side='left', fill='both', expand=True)
    def kind(): return gnames[game.get()]
    def pad(): return pname[pad_var.get()]
    def sec(): return controls.PAD[pad()]['section']
    def sections(k=None):
        k = k or kind(); return controls.effective(k, pads_saved.get(k))
    def cur(): return sections()[sec()]
    def save_sections(k, d):
        dflt = controls.default_sections(k); diff = {}
        for sc, vals in d.items():
            ch = {a: v for a, v in vals.items() if v != dflt[sc].get(a)}
            if ch: diff[sc] = ch
        if diff: pads_saved[k] = diff
        else: pads_saved.pop(k, None)
        persist()
    icons = {}
    def icon(name):
        if not name: return None
        if name not in icons:
            try: icons[name] = tk.PhotoImage(file=os.path.join(data, 'controls', name + '.png'))
            except Exception: icons[name] = None
        return icons[name]
    spots_cache = {}
    def spots():
        """the pad's buttons: (id, label, token, icon, x, y); a button with no known number takes the one typed for it"""
        p = pad(); out = []
        for sid, label, tok, ic, x, y in controls.SPOTS[p]:
            if tok is None: tok = spotnum.get('%s:%s' % (p, sid))
            out.append((sid, label, tok, ic, x, y))
        return out
    rows = {}
    ttk.Label(left, text="Game button   →   pad button(s)", style='Head.TLabel').grid(row=0, column=0, columnspan=3, sticky='w', pady=(0, 6))
    rowhost = ttk.Frame(left); rowhost.grid(row=1, column=0, columnspan=3, sticky='nw')
    def build_rows():
        for w in rowhost.winfo_children(): w.destroy()
        rows.clear()
        acts, hints = controls.GAME_ACTIONS[kind()]
        for i, a in enumerate(acts):
            txt = controls.label(kind(), a) + ("  (%s)" % hints[a] if a in hints else "")
            rb = ttk.Radiobutton(rowhost, text=txt, variable=sel, value=a, width=24, command=lambda: redraw())
            rb.grid(row=i, column=0, sticky='w', pady=1)
            lab = ttk.Label(rowhost, text="", width=30, wraplength=240, justify='left'); lab.grid(row=i, column=1, sticky='w', padx=6)
            ttk.Button(rowhost, text="Clear", width=5, command=lambda a=a: clear(a)).grid(row=i, column=2, padx=(0, 2))
            rows[a] = lab
        if sel.get() not in acts: sel.set(acts[0])
    def clear(a):
        d = sections(); d[sec()][a] = []; save_sections(kind(), d); refresh()
        status.set("%s: nothing is on it now." % controls.label(kind(), a))
    def refresh():
        d = cur(); p = pad()
        for a, lab in rows.items():
            toks = d.get(a, [])
            lab.configure(text=", ".join(controls.token_label(p, t) for t in toks) if toks else "(nothing)")
        choices = controls.STICK_CHOICES[sec()]
        stick_cb.configure(values=[c[1] for c in choices])
        stick_var.set(dict(choices).get(d.get('stick'), choices[0][1]))
        stick_lab.configure(text="The game's stick comes from:")
        redraw()
        update_summary()
    def set_stick(e=None):
        choices = controls.STICK_CHOICES[sec()]; v = [c[0] for c in choices if c[1] == stick_var.get()]
        if not v: return
        d = sections(); d[sec()]['stick'] = v[0]; save_sections(kind(), d); refresh()
    def assign(sid, label, tok):
        if tok is None:
            n = simpledialog.askinteger("Button number", "No number is known for %s.\nType the button number the console reports for it "
                                        "(0-63; the first run's oot.log / the game's log lists them):" % label, parent=root, minvalue=0, maxvalue=63)
            if n is None: return
            spotnum['%s:%s' % (pad(), sid)] = 'j%d' % n; tok = 'j%d' % n
        a = sel.get(); d = sections(); lst = d[sec()][a]
        if tok in lst:
            lst.remove(tok); status.set("%s  no longer on %s." % (label, controls.label(kind(), a)))
        else:
            for other, v in d[sec()].items():
                if other != 'stick' and tok in v: v.remove(tok)        # one pad button, one game button
            lst.append(tok); status.set("%s  →  %s" % (label, controls.label(kind(), a)))
        save_sections(kind(), d); refresh()
    stick_lab = ttk.Label(left, text="")
    stick_lab.grid(row=2, column=0, columnspan=2, sticky='w', pady=(10, 2))
    stick_cb = ttk.Combobox(left, textvariable=stick_var, state='readonly', width=16)
    stick_cb.grid(row=2, column=2, sticky='e', pady=(10, 2)); stick_cb.bind('<<ComboboxSelected>>', set_stick)
    hint = ttk.Label(left, style='Muted.TLabel', wraplength=420, justify='left', text="Click a game button, then click pad buttons (on the picture or in the "
                     "list under it) to put them on it; click one again to take it off. A pad button presses one game button.\n\n" + controls.RESERVED +
                     "\n\nWithout a custom mapping every game keeps its own built-in layout. Smash and the others read this mapping instead of "
                     "their built-in extras (Smash's jump on the bottom button and its smash flick).")
    hint.grid(row=3, column=0, columnspan=3, sticky='w', pady=(10, 6))
    def reset_pad():
        d = sections(); d[sec()] = controls.default_sections(kind())[sec()]; save_sections(kind(), d); refresh()
        status.set("This pad is back to the game's built-in layout.")
    def reset_game():
        pads_saved.pop(kind(), None); persist(); refresh()
        status.set("Every pad is back to the game's built-in layout.")
    def export():
        k = kind(); base = out.get().strip()
        gdir = os.path.join(base, 'Games', 'Native', C.GAMES[k][0]) if base else ''
        init = gdir if os.path.isdir(gdir) else (base if os.path.isdir(base) else os.path.expanduser('~'))
        path = filedialog.asksaveasfilename(title="Save buttons.txt for %s" % C.GAMES[k][0], initialdir=init, initialfile='buttons.txt',
                                            defaultextension='.txt', filetypes=[("buttons.txt", "*.txt"), ("All files", "*.*")])
        if not path: return
        try:
            C.write_buttons(path, k, sections(k))
            status.set("Saved %s" % path)
        except Exception as e:
            messagebox.showerror("Could not save", str(e))
    bf = ttk.Frame(left); bf.grid(row=4, column=0, columnspan=3, sticky='w')
    ttk.Button(bf, text="Reset this pad", command=reset_pad).pack(side='left')
    ttk.Button(bf, text="Reset game", command=reset_game).pack(side='left', padx=6)
    ttk.Button(bf, text="Save buttons.txt...", command=export).pack(side='left')
    def show_text():
        k = kind()
        txt = controls.layout_text(k, sections(k), title="%s  (%s)" % (C.GAMES[k][0], "your custom mapping" if controls.is_custom(k, pads_saved.get(k)) else "built-in layout"))
        w = tk.Toplevel(root); w.title("Controls: %s" % C.GAMES[k][0])
        t = tk.Text(w, width=78, height=34, wrap='none', font=('Consolas', 10)); t.insert('1.0', txt); t.configure(state='disabled')
        t.pack(fill='both', expand=True, padx=6, pady=6)
        def copy():
            w.clipboard_clear(); w.clipboard_append(txt)
        bb = ttk.Frame(w); bb.pack(fill='x', padx=6, pady=(0, 6))
        ttk.Button(bb, text="Copy", command=copy).pack(side='left'); ttk.Button(bb, text="Close", command=w.destroy).pack(side='left', padx=6)
    ttk.Button(bf, text="Show as text...", command=show_text).pack(side='left', padx=6)
    canvas = tk.Canvas(right, width=560, height=390, highlightthickness=1)
    canvas.pack(anchor='n')
    themed.append(lambda: (canvas.configure(bg=P['field'], highlightbackground=P['border']), redraw()))
    palette = ttk.Frame(right); palette.pack(anchor='w', fill='x', pady=(8, 0))
    ttk.Label(controls_tab, textvariable=status, style='Muted.TLabel', wraplength=900, justify='left').pack(fill='x', padx=12, pady=(2, 8))
    pics = {}
    CON_XY = {'l': (110, 38), 'r': (450, 38), 'hu': (130, 130), 'hd': (130, 210), 'hl': (90, 170), 'hr': (170, 170),
              'top': (430, 126), 'bottom': (430, 214), 'left': (386, 170), 'right': (474, 170), 'select': (250, 232), 'start': (320, 232)}
    def short(a): return {'start': "St", 'sel': "Se", 'white': "Wh", 'black': "Bl", 'back': "Bk", 'lt': "LT", 'rt': "RT", 'ls': "LS", 'rs': "RS"}.get(a, controls.label(kind(), a).replace("C-", "C").replace("D-Pad ", "D"))[:4]
    def owners(tok, d):
        return [a for a, v in d.items() if a != 'stick' and tok in v]
    def pad_img(): return controls.PAD[pad()]['image'] is not None
    def draw_marker(x, y, tok, label, d, big=False):
        a = sel.get(); own = owners(tok, d) if tok else []
        r = 12 if pad() == 'console' else 15
        tag = 'spot'
        if tok and a in own:
            cid = canvas.create_oval(x - r, y - r, x + r, y + r, fill=P['accent'], outline=P['accent_fg'], width=3, tags=(tag,))
        elif own:
            cid = canvas.create_oval(x - r + 2, y - r + 2, x + r - 2, y + r - 2, fill=P['sel'], outline=P['accent'], width=2, tags=(tag,))
        else:
            cid = canvas.create_oval(x - r + 3, y - r + 3, x + r - 3, y + r - 3, outline=P['mark'] if tok is None else ('#ffffff' if pad_img() else P['muted']), width=2, dash=(3, 2), tags=(tag,))
        if own:
            canvas.create_text(x, y, text="/".join(short(o) for o in own[:2]), fill=P['accent_fg'] if a in own else P['fg'], font=('Segoe UI', 7, 'bold'), tags=(tag,))
        return cid
    def redraw():
        if not rows: return
        canvas.delete('all')
        p = pad(); d = cur(); c = controls.PAD[p]; sp = spots()
        if c['image']:
            if c['image'] not in pics:
                try: pics[c['image']] = tk.PhotoImage(file=os.path.join(data, 'controls', c['image']))
                except Exception: pics[c['image']] = None
            im = pics[c['image']]
            if im: canvas.configure(width=im.width(), height=im.height()); canvas.create_image(0, 0, image=im, anchor='nw')
        else:
            canvas.configure(width=560, height=300)
            canvas.create_rectangle(40, 70, 520, 280, outline=P['border'], width=3)
            canvas.create_rectangle(70, 20, 170, 56, outline=P['border'], width=2); canvas.create_rectangle(390, 20, 490, 56, outline=P['border'], width=2)
            canvas.create_text(280, 150, text="The console's own pad", fill=P['muted'], font=('Segoe UI', 11))
        for sid, label, tok, ic, x, y in sp:
            if x is None: continue
            cid = draw_marker(x, y, tok, label, d)
            canvas.tag_bind(cid, '<Button-1>', lambda e, s=(sid, label, tok): assign(*s))
            canvas.tag_bind(cid, '<Enter>', lambda e, s=(sid, label, tok): hover(*s))
        if p == 'console':
            canvas.create_text(384 + 16, 275, anchor='w', text="Home", fill='#ffffff', font=('Segoe UI', 8))
            canvas.create_text(8, canvas.winfo_reqheight() - 6, anchor='sw', fill='#c8c8c8', font=('Segoe UI', 8),
                               text="Home leaves the game (hold ~1 s) and cannot be mapped.")
        build_palette(sp)
    def hover(sid, label, tok):
        status.set("%s%s" % (label, "" if tok is None else "   (%s)" % tok) + ("  -  no number known: click to type one" if tok is None else ""))
    palette_key = [None]
    def build_palette(sp):
        key = (pad(), kind(), sel.get(), tuple(sorted((k, tuple(v) if isinstance(v, list) else v) for k, v in cur().items())), P.get('bg'))
        if palette_key[0] == key: return
        palette_key[0] = key
        for w in palette.winfo_children(): w.destroy()
        d = cur(); a = sel.get(); col = 0; row = 0; scol = 0
        f1 = ttk.Frame(palette); f1.pack(anchor='w'); f2 = ttk.Frame(palette); f2.pack(anchor='w', pady=(4, 0))
        for sid, label, tok, ic, x, y in sp:
            on = tok is not None and tok in d.get(a, [])
            stick = sid[:2] in ('ls', 'rs') and len(sid) == 3          # a stick direction: words, not four identical pictures
            im = None if stick else icon(ic)
            if stick:
                txt = ("L" if sid[0] == 'l' else "R") + "-stick " + {'u': "\u2191", 'd': "\u2193", 'l': "\u2190", 'r': "\u2192"}[sid[2]]
                b = ttk.Button(f2, text=txt, width=11, style='Chip.Accent.TButton' if on else 'Chip.TButton', command=lambda s=(sid, label, tok): assign(*s))
                b.grid(row=scol // 4, column=scol % 4, padx=2, pady=2); scol += 1
            else:
                b = ttk.Button(f1, text=label if im is None else "", image=im, compound='center' if im is None else None,
                               style='Chip.Accent.TButton' if on else 'Chip.TButton', command=lambda s=(sid, label, tok): assign(*s))
                if im is None: b.configure(width=15)
                b.grid(row=row, column=col, padx=2, pady=2)
                col += 1
                if col >= (8 if im else 3): col = 0; row += 1
            b.bind('<Enter>', lambda e, s=(sid, label, tok): hover(*s))
        ob = ttk.Button(palette, text="Other button number...", command=lambda: other_number())
        if any(t[2] is None for t in sp): ob.pack(anchor='w', pady=(6, 0))
    def other_number():
        n = simpledialog.askinteger("Button number", "Button number (0-63) the console reports for the pad button:", parent=root, minvalue=0, maxvalue=63)
        if n is not None: assign('num%d' % n, "button %d" % n, 'j%d' % n)
    def rebuild(e=None):
        palette_key[0] = None; build_rows(); refresh(); persist()
    gcb.bind('<<ComboboxSelected>>', rebuild)
    ccb.bind('<<ComboboxSelected>>', rebuild)

    # ---------------------------------------------------------------- Convert
    use_custom = tk.BooleanVar(value=S.get('use_custom', False))
    ttk.Label(convert_tab, text="Convert", style='Head.TLabel').pack(anchor='w', padx=8, pady=(10, 2))
    summary = tk.StringVar()
    ttk.Label(convert_tab, textvariable=summary, justify='left', wraplength=840).pack(anchor='w', padx=8, pady=(0, 6))
    cc = ttk.Checkbutton(convert_tab, text="Use my custom button mapping (buttons.txt) in the converted games (set on the Controls tab)", variable=use_custom, command=lambda: (update_summary(), persist()))
    cc.pack(anchor='w', padx=8, pady=2)
    mapinfo = tk.StringVar()
    ttk.Label(convert_tab, textvariable=mapinfo, style='Muted.TLabel', justify='left', wraplength=840).pack(anchor='w', padx=30, pady=(0, 6))
    btn = ttk.Button(convert_tab, text="Convert", style='Accent.TButton')
    btn.pack(anchor='e', padx=10, pady=4)
    lf = ttk.Frame(convert_tab); lf.pack(fill='both', expand=True, padx=8, pady=(2, 8))
    logbox = tk_text(lf, height=20, width=90, state='disabled', wrap='word', font=('Consolas', 9))
    sb = ttk.Scrollbar(lf, command=logbox.yview); logbox.configure(yscrollcommand=sb.set)
    sb.pack(side='right', fill='y'); logbox.pack(side='left', fill='both', expand=True)
    def log(msg):
        def w():
            logbox.config(state='normal'); logbox.insert('end', msg + '\n'); logbox.see('end'); logbox.config(state='disabled')
        root.after(0, w)
    def jobs_now():
        return [(k, vars_[k].get().strip()) for k in C.GAMES if vars_[k].get().strip()]
    def update_summary():
        j = jobs_now()
        summary.set("Games to convert: " + (", ".join(C.GAMES[k][0] for k, _ in j) if j else "none yet (choose ROMs on the Games tab)") +
                    "\nHD textures: " + (", ".join(C.GAMES[k][0] for k, _ in j if k in hdpacks.PACKS and hd_on[k].get()) or "none (tick them on the Games tab)") +
                    "\nOutput folder: " + (out.get().strip() or "(not set)"))
        custom = [C.GAMES[k][0] for k in C.CONTROLS_GAMES if controls.is_custom(k, pads_saved.get(k))]
        mapinfo.set(("Custom button mappings saved for: " + ", ".join(custom)) if custom else "No custom mappings yet; every game keeps its built-in layout.")
    nb.bind('<<NotebookTabChanged>>', lambda e: update_summary())
    def go():
        jobs = jobs_now()
        if not jobs: messagebox.showinfo("Nothing to do", "Choose at least one ROM on the Games tab."); nb.select(games_tab); return
        for k, p in jobs:
            if not os.path.isfile(p): messagebox.showerror("Missing file", p); nb.select(games_tab); return
        if not out.get().strip(): messagebox.showerror("Output", "Choose an output folder on the Games tab."); nb.select(games_tab); return
        opts = {'hd': {k: hd_src[k] for k, _ in jobs if k in hdpacks.PACKS and hd_on[k].get()}}
        for k, v in opts['hd'].items():
            if v and not os.path.exists(v): messagebox.showerror("Missing file", "The texture pack of %s:\n%s" % (C.GAMES[k][0], v)); nb.select(games_tab); return
        if use_custom.get():
            opts['pads'] = {k: pads_saved.get(k, {}) for k, _ in jobs}
        persist()
        btn.config(state='disabled')
        def work():
            try: C.run_jobs(jobs, out.get().strip(), log, opts=opts)
            finally: root.after(0, lambda: (btn.config(state='normal'), hd_show()))
        threading.Thread(target=work, daemon=True).start()
    btn.config(command=go)
    log("Nothing is uploaded anywhere; everything runs on this PC. Super Smash Bros. takes several minutes.")

    def persist():
        d = dict(S); d.pop('cams', None)                    # (the older versions' camera choices)
        d.update(dark=dark.get(), out=out.get(), roms={k: v.get() for k, v in vars_.items()},
                 hd={k: v.get() for k, v in hd_on.items()}, hd_src=dict(hd_src), pads=pads_saved, spotnum=spotnum, use_custom=use_custom.get(), ctl_game=game.get(), ctl_pad2=pname[pad_var.get()])
        C.save_settings(d)
    root.protocol('WM_DELETE_WINDOW', lambda: (persist(), root.destroy()))
    apply_theme(); build_rows(); refresh(); hd_show(); update_summary()
    root.mainloop()
