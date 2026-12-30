#!/usr/bin/env python3
import tkinter as tk
from tkinter import filedialog, messagebox, colorchooser, simpledialog
from datetime import datetime
import os, subprocess, json, math, platform, sys, traceback

SD = os.path.join(os.path.expanduser("~"), ".minios")
SF = os.path.join(SD, "state.json")

class Store:
    def __init__(s):
        os.makedirs(SD, exist_ok=True)
        s.d = {}
        if os.path.exists(SF):
            try:
                with open(SF) as f: s.d = json.load(f)
            except: s.d = {}
    def get(s, k, d=None): return s.d.get(k, d)
    def set(s, k, v):
        s.d[k] = v
        with open(SF, "w") as f: json.dump(s.d, f, default=str)

T = {
    "taskbar":"#1F1F1F","tb_hov":"#2D2D2D","title":"#2D2D2D",
    "win":"#202020","surf":"#2D2D2D","surf2":"#333333",
    "acc":"#60CDFF","acc_d":"#0078D7","txt":"#FFFFFF",
    "dim":"#AAAAAA","menu":"#2D2D2D","mhov":"#3D3D3D",
    "btn":"#333333","btnh":"#3D3D3D","close":"#C42B1C",
    "desk":"#0D1117","inp":"#1A1A1A"
}
F = "Segoe UI"
M = "Courier"

class OS:
    def __init__(s, root):
        s.root = root
        s.root.title("MiniOS 11 (Endless buster)")
        s.store = Store()
        s.wins = []
        s.notifs = []
        s.vol = s.store.get("vol", 75)
        root.configure(bg=T["desk"])
        s.desk = tk.Frame(root, bg=T["desk"])
        s.desk.pack(fill=tk.BOTH, expand=True)
        s.desk.bind("<Button-3>", lambda e: s._desk_ctx(e, None))
        s._icons()
        s._taskbar()
        s._tick()
        s._start()
        root.bind("<Escape>", lambda e: s.start.withdraw())
        root.after(500, s._restore)

    def _icons(s):
        for i, (ic, nm) in enumerate([("[PC]","This PC"),("[RB]","Recycle Bin"),("[NP]","Notepad")]):
            l = tk.Label(s.desk, text=f"{ic}\n{nm}", font=(F,9), bg=T["desk"], fg=T["txt"], width=10)
            l.place(x=20, y=20+i*70)
            l.bind("<Double-Button-1>", lambda e,n=nm: s._icon_act(n))

    def _icon_act(s, n):
        if n=="This PC": s.exp()
        elif n=="Notepad": s.np()
        elif n=="Recycle Bin": s.rb()

    def _desk_ctx(s, e, nm=None):
        m = tk.Menu(s.root, tearoff=0, font=(F,9), bg=T["menu"], fg=T["txt"], activebackground=T["mhov"])
        if nm:
            m.add_command(label="Open", command=lambda: s._icon_act(nm))
        else:
            m.add_command(label="Refresh", command=s._icons)
            m.add_command(label="New Text File", command=s.np)
            m.add_command(label="Settings", command=s.st)
        m.tk_popup(e.x_root, e.y_root)

    def _taskbar(s):
        s.tb = tk.Frame(s.root, bg=T["taskbar"], height=48)
        s.tb.pack(side=tk.BOTTOM, fill=tk.X)
        s.tb.pack_propagate(False)
        c = tk.Frame(s.tb, bg=T["taskbar"])
        c.pack(expand=True)
        tk.Button(c, text="[W]", font=(F,14,"bold"), bg=T["taskbar"], fg=T["acc"],
                  relief=tk.FLAT, width=3, command=s._tog_start).pack(side=tk.LEFT, padx=4)
        s.tba = tk.Frame(c, bg=T["taskbar"])
        s.tba.pack(side=tk.LEFT, padx=4)
        tr = tk.Frame(s.tb, bg=T["taskbar"])
        tr.pack(side=tk.RIGHT, padx=10)
        s.vl = tk.Label(tr, text="VOL", font=(F,8), bg=T["taskbar"], fg=T["txt"], cursor="hand2")
        s.vl.pack(side=tk.RIGHT, padx=4)
        s.vl.bind("<Button-1>", s._vol_pop)
        s.cl = tk.Label(tr, text="", bg=T["taskbar"], fg=T["txt"], font=(F,9))
        s.cl.pack(side=tk.RIGHT, padx=4)
        s.cl.bind("<Button-1>", s._cal_pop)
        s.dt = tk.Label(tr, text="", bg=T["taskbar"], fg=T["txt"], font=(F,9))
        s.dt.pack(side=tk.RIGHT, padx=4)

    def _tick(s):
        n = datetime.now()
        s.cl.config(text=n.strftime("%H:%M"))
        s.dt.config(text=n.strftime("%m/%d/%Y"))
        s.cl.after(1000, s._tick)

    def _start(s):
        s.start = tk.Toplevel(s.root)
        s.start.withdraw()
        s.start.overrideredirect(True)
        s.start.configure(bg=T["surf"])
        s.start.geometry("440x420+400+200")
        f = tk.Frame(s.start, bg=T["surf"])
        f.pack(fill=tk.BOTH, expand=True, padx=20, pady=16)
        tk.Entry(f, font=(F,10), bg=T["surf2"], fg=T["txt"], relief="flat",
                 insertbackground=T["txt"]).pack(fill=tk.X, pady=(0,12), ipady=6)
        tk.Label(f, text="Pinned", font=(F,9,"bold"), bg=T["surf"], fg=T["dim"]).pack(anchor="w", pady=(0,6))
        g = tk.Frame(f, bg=T["surf"])
        g.pack(fill=tk.X)
        for c in range(3): g.columnconfigure(c, weight=1)
        apps = [("Notepad",s.np),("Calculator",s.calc),("Explorer",s.exp),
                ("Terminal",s.term),("Paint",s.paint),("Browser",s.browser),
                ("Settings",s.st),("Sticky",s.sticky),("Clock",s.clk),
                ("About",s.about)]
        for i,(nm,cmd) in enumerate(apps):
            r,c = divmod(i,3)
            b = tk.Button(g, text=f" {nm} ", font=(F,9), bg=T["surf"], fg=T["txt"],
                          relief=tk.FLAT, activebackground=T["mhov"], command=cmd, height=2)
            b.grid(row=r,column=c,sticky="nsew",padx=3,pady=3)
        bot = tk.Frame(f, bg=T["surf"])
        bot.pack(fill=tk.X, pady=(12,0))
        tk.Label(bot, text="User", font=(F,9), bg=T["surf"], fg=T["txt"]).pack(side=tk.LEFT)
        tk.Button(bot, text="Power", font=(F,9), bg=T["surf"], fg=T["dim"],
                  relief=tk.FLAT, command=s._power).pack(side=tk.RIGHT)

    def _tog_start(s):
        if s.start.state() == "withdrawn":
            s.start.deiconify(); s.start.lift()
        else:
            s.start.withdraw()

    def _power(s):
        s.start.withdraw()
        m = tk.Toplevel(s.root)
        m.overrideredirect(True)
        m.configure(bg=T["surf"])
        m.geometry("140x90+40+600")
        for t,c in [("Sleep",lambda: s._toast("Sys","Sleeping")),
                    ("Shut Down",lambda: (s._save(), s.root.destroy()))]:
            tk.Button(m, text=f" {t} ", font=(F,9), bg=T["surf"], fg=T["txt"],
                      relief=tk.FLAT, anchor="w", command=c).pack(fill=tk.X)
        m.bind("<Button-1>", lambda e: m.destroy())

    def _vol_pop(s, e):
        p = tk.Toplevel(s.root)
        p.overrideredirect(True)
        p.configure(bg=T["surf"])
        p.geometry(f"200x70+{s.vl.winfo_rootx()-160}+{s.vl.winfo_rooty()+30}")
        sc = tk.Scale(p, from_=0, to=100, orient=tk.HORIZONTAL, bg=T["surf"],
                      fg=T["txt"], troughcolor=T["surf2"], highlightthickness=0,
                      showvalue=True, command=lambda v: s.store.set("vol", int(v)))
        sc.set(s.vol)
        sc.pack(fill=tk.X, padx=12, pady=8)
        p.bind("<Button-1>", lambda e: p.destroy())

    def _cal_pop(s, e):
        p = tk.Toplevel(s.root)
        p.overrideredirect(True)
        p.configure(bg=T["surf"])
        p.geometry(f"200x100+{s.cl.winfo_rootx()-160}+{s.cl.winfo_rooty()+30}")
        n = datetime.now()
        tk.Label(p, text=n.strftime("%A, %B %d, %Y"), font=(F,10,"bold"),
                 bg=T["surf"], fg=T["txt"]).pack(pady=8)
        tk.Label(p, text=n.strftime("%H:%M:%S"), font=(M,18),
                 bg=T["surf"], fg=T["acc"]).pack()
        p.bind("<Button-1>", lambda e: p.destroy())

    def _toast(s, t, m):
        w = tk.Toplevel(s.root)
        w.overrideredirect(True)
        w.configure(bg=T["surf"])
        w.geometry(f"280x50+{s.root.winfo_rootx()+s.root.winfo_width()-320}+{s.root.winfo_rooty()+s.root.winfo_height()-100}")
        tk.Label(w, text=t, font=(F,9,"bold"), bg=T["surf"], fg=T["txt"]).pack(anchor="w", padx=10, pady=(6,0))
        tk.Label(w, text=m, font=(F,8), bg=T["surf"], fg=T["dim"]).pack(anchor="w", padx=10)
        s.root.after(3000, w.destroy)

    def win(s, title, size="550x400", key=None):
        w = tk.Toplevel(s.root)
        w.title(title)
        pos = s.store.get(f"pos_{key or title}")
        w.geometry(f"{size.split('x')[0]}x{size.split('x')[1]}+{pos[0]}+{pos[1]}" if pos else size)
        w.configure(bg=T["win"])
        w.attributes("-topmost", True)
        s.root.after(10, lambda: w.attributes("-topmost", False))
        bar = tk.Frame(w, bg=T["title"], height=30)
        bar.pack(fill=tk.X)
        bar.pack_propagate(False)
        tk.Label(bar, text=f" {title} ", bg=T["title"], fg=T["txt"], font=(F,9)).pack(side=tk.LEFT, padx=4)
        bc = tk.Button(bar, text="X", bg=T["title"], fg=T["dim"], relief=tk.FLAT, font=(F,9), command=w.destroy)
        bc.pack(side=tk.RIGHT, padx=2, ipady=4)
        bc.bind("<Enter>", lambda e: bc.config(bg=T["close"], fg="white"))
        bc.bind("<Leave>", lambda e: bc.config(bg=T["title"], fg=T["dim"]))
        bm = tk.Button(bar, text="_", bg=T["title"], fg=T["dim"], relief=tk.FLAT, font=(F,9), command=w.withdraw)
        bm.pack(side=tk.RIGHT, padx=2, ipady=4)
        bm.bind("<Enter>", lambda e: bm.config(bg=T["surf2"]))
        bm.bind("<Leave>", lambda e: bm.config(bg=T["title"]))
        mx = {"v": False}
        def tmax():
            if not mx["v"]:
                w._pg = w.geometry()
                w.geometry(f"{s.root.winfo_width()}x{s.root.winfo_height()-48}+0+0")
                mx["v"] = True
            else:
                w.geometry(w._pg); mx["v"] = False
        bq = tk.Button(bar, text="[]", bg=T["title"], fg=T["dim"], relief=tk.FLAT, font=(F,9), command=tmax)
        bq.pack(side=tk.RIGHT, padx=2, ipady=4)
        bq.bind("<Enter>", lambda e: bq.config(bg=T["surf2"]))
        bq.bind("<Leave>", lambda e: bq.config(bg=T["title"]))
        def pr(e): w._px, w._py = e.x, e.y
        def dg(e):
            if mx["v"]:
                w.geometry(w._pg); mx["v"] = False; return
            nx = w.winfo_x()+e.x-w._px; ny = w.winfo_y()+e.y-w._py
            sw = s.root.winfo_width()
            if ny <= 0: w.geometry(f"{sw}x{s.root.winfo_height()-48}+0+0")
            elif nx <= 0: w.geometry(f"{sw//2}x{s.root.winfo_height()-48}+0+0")
            elif nx+w.winfo_width() >= sw: w.geometry(f"{sw//2}x{s.root.winfo_height()-48}+{sw//2}+0")
            else: w.geometry(f"+{nx}+{ny}")
        def rl(e): s.store.set(f"pos_{key or title}", [w.winfo_x(), w.winfo_y()])
        bar.bind("<ButtonPress-1>", pr)
        bar.bind("<B1-Motion>", dg)
        bar.bind("<ButtonRelease-1>", rl)
        bar.bind("<Double-Button-1>", lambda e: tmax())
        tb = tk.Button(s.tba, text=f" {title[:10]} ", font=(F,8), bg=T["taskbar"], fg=T["txt"],
                       relief=tk.FLAT, activebackground=T["tb_hov"],
                       command=lambda: (w.deiconify(), w.lift()))
        tb.pack(side=tk.LEFT, padx=2, pady=4, ipady=3)
        def od():
            tb.destroy()
            s.wins = [x for x in s.wins if x is not w]
            s._save()
        w.protocol("WM_DELETE_WINDOW", od)
        s.wins.append(w)
        return w, bar

    def menubar(s, w, menus):
        mb = tk.Frame(w, bg=T["win"], height=26)
        mb.pack(fill=tk.X)
        mb.pack_propagate(False)
        for mn, items in menus.items():
            menu = tk.Menu(mb, tearoff=0, font=(F,9), bg=T["menu"], fg=T["txt"], activebackground=T["mhov"])
            for lbl, cmd in items:
                if lbl == "---": menu.add_separator()
                else: menu.add_command(label=lbl, command=cmd)
            l = tk.Label(mb, text=f" {mn} ", bg=T["win"], fg=T["txt"], font=(F,9))
            l.pack(side=tk.LEFT)
            l.bind("<Button-1>", lambda e, m=menu: m.tk_popup(e.x_root, e.y_root+26))
            l.bind("<Enter>", lambda e, l=l: l.config(bg=T["mhov"]))
            l.bind("<Leave>", lambda e, l=l: l.config(bg=T["win"]))
        return mb

    def _save(s):
        s.store.set("session", [w.title() for w in s.wins if w.winfo_exists()])

    def _restore(s):
        for a in s.store.get("session", []):
            m = {"Notepad": s.np, "File Explorer": s.exp, "Terminal": s.term,
                 "Paint": s.paint, "Calculator": s.calc, "Settings": s.st}
            if a in m:
                try: m[a](silent=True)
                except: pass

    def np(s, silent=False, filepath=None):
        if not silent: s.start.withdraw()
        w, _ = s.win("Notepad", "600x420", key="np")
        tx = tk.Text(w, font=(M,11), bg=T["inp"], fg=T["txt"], insertbackground="white",
                     wrap=tk.NONE, undo=True, relief="flat", padx=8, pady=8)
        tx.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        sb = tk.Scrollbar(w, command=tx.yview, bg=T["win"], troughcolor=T["win"], relief="flat")
        tx.configure(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        tx.pack_forget()
        tx.pack(fill=tk.BOTH, expand=True, padx=2, pady=2, before=sb)
        st = tk.Label(w, text="Ln 1, Col 1", font=(F,8), bg=T["surf"], fg=T["dim"])
        st.pack(fill=tk.X, side=tk.BOTTOM)
        def us(*a):
            p = tx.index(tk.INSERT); ln, col = p.split(".")
            st.config(text=f"Ln {ln}, Col {int(col)+1}")
        tx.bind("<KeyRelease>", us); tx.bind("<Button-1>", us)
        def asave(*a): s.store.set("np_text", tx.get("1.0", tk.END).strip())
        tx.bind("<<Modified>>", asave)
        if filepath and os.path.exists(filepath):
            with open(filepath, "r", errors="replace") as f:
                tx.insert("1.0", f.read())
        else:
            sv = s.store.get("np_text", "")
            if sv: tx.insert("1.0", sv)
        def dnew(): tx.delete("1.0", tk.END); s.store.set("np_text", "")
        def dop():
            p = filedialog.askopenfilename(filetypes=[("All","*.*")])
            if p:
                with open(p, "r", errors="replace") as f:
                    tx.delete("1.0", tk.END); tx.insert("1.0", f.read())
        def dsav():
            p = filedialog.asksaveasfilename(defaultextension=".txt")
            if p:
                with open(p, "w") as f: f.write(tx.get("1.0", tk.END))
                s._toast("Notepad", "Saved")
        def dfind():
            q = simpledialog.askstring("Find", "Find:", parent=w)
            if q:
                tx.tag_remove("fnd", "1.0", tk.END)
                i = tx.search(q, "1.0", stopindex=tk.END)
                if i:
                    tx.tag_add("fnd", i, f"{i}+{len(q)}c")
                    tx.tag_config("fnd", background="#FFFF00", foreground="#000")
                    tx.see(i)
                else: s._toast("Notepad", "Not found")
        s.menubar(w, {
            "File": [("New", dnew), ("Open...", dop), ("Save", dsav), ("---", None), ("Exit", w.destroy)],
            "Edit": [("Undo", lambda: tx.event_generate("<<Undo>>")), ("Find...", dfind),
                     ("Select All", lambda: tx.tag_add(tk.SELECT, "1.0", tk.END))],
            "Help": [("About", lambda: messagebox.showinfo("Notepad", "MiniOS Notepad"))],
        })
        tx.pack_forget()
        tx.pack(fill=tk.BOTH, expand=True, padx=2, pady=2, before=sb)

    def calc(s, silent=False):
        if not silent: s.start.withdraw()
        w, _ = s.win("Calculator", "300x420", key="calc")
        dp = tk.Entry(w, font=(M,20), bg=T["win"], fg=T["txt"], bd=0, justify="right", relief="flat")
        dp.pack(fill=tk.X, padx=12, pady=(8,4))
        dp.insert(0, s.store.get("calc_v", "0"))
        st = {"v": s.store.get("calc_v", "0")}
        def pr(c):
            if c == "C": st["v"] = "0"
            elif c == "B": st["v"] = st["v"][:-1] or "0"
            elif c == "=":
                try: st["v"] = str(eval(st["v"]))
                except: st["v"] = "Err"
            elif c in ("sin","cos","tan","sqrt","x2","log"):
                try:
                    v = float(st["v"])
                    st["v"] = str({"sin":math.sin(math.radians(v)),"cos":math.cos(math.radians(v)),
                    "tan":math.tan(math.radians(v)),"sqrt":math.sqrt(v),"x2":v**2,"log":math.log10(v)}[c])
                except: st["v"] = "Err"
            else:
                if st["v"]=="0" and c not in ".+-*/": st["v"]=c
                else: st["v"]+=c
            dp.delete(0, tk.END); dp.insert(0, st["v"])
            s.store.set("calc_v", st["v"])
        sf = tk.Frame(w, bg=T["win"]); sf.pack(fill=tk.X, padx=10, pady=2)
        for b in ["sin","cos","tan","sqrt","x2","log"]:
            tk.Button(sf, text=b, font=(F,8), width=3, bg=T["surf2"], fg=T["txt"], relief="flat",
                      command=lambda c=b: pr(c)).pack(side=tk.LEFT, expand=True, padx=2)
        for row in [["C","B","/","*"],["7","8","9","-"],["4","5","6","+"],["1","2","3","="],["0",".","",""]]:
            fr = tk.Frame(w, bg=T["win"]); fr.pack(fill=tk.X, padx=10, pady=2)
            for b in row:
                if b:
                    tk.Button(fr, text=b, font=(F,13), width=3,
                              bg=T["acc_d"] if b=="=" else T["btn"], fg="white", relief="flat",
                              command=lambda c=b: pr(c)).pack(side=tk.LEFT, expand=True, padx=2, ipady=5)
                else:
                    tk.Label(fr, width=3, bg=T["win"]).pack(side=tk.LEFT, expand=True, padx=2)

    def exp(s, silent=False, path=None):
        if not silent: s.start.withdraw()
        w, _ = s.win("File Explorer", "650x420", key="exp")
        lp = path or s.store.get("exp_p", os.path.expanduser("~"))
        pv = tk.StringVar(value=lp)
        en = tk.Entry(w, textvariable=pv, font=(M,10), bg=T["inp"], fg=T["txt"], relief="solid", bd=1)
        en.pack(fill=tk.X, padx=8, pady=(8,4))
        lf = tk.Frame(w, bg=T["win"]); lf.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)
        sb = tk.Scrollbar(lf, orient=tk.VERTICAL, bg=T["win"], troughcolor=T["win"], relief="flat")
        cv = tk.Canvas(lf, yscrollcommand=sb.set, bg=T["win"], highlightthickness=0)
        sb.config(command=cv.yview)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        cv.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        inner = tk.Frame(cv, bg=T["win"])
        cv.create_window((0,0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: cv.configure(scrollregion=cv.bbox("all")))
        stl = tk.Label(w, text="", font=(F,8), bg=T["surf"], fg=T["dim"])
        stl.pack(fill=tk.X, side=tk.BOTTOM)
        s._exp_p = lp
        def nav(p=None):
            if p: pv.set(p)
            p = pv.get()
            if os.path.isdir(p):
                os.chdir(p); s.store.set("exp_p", p); s._exp_p = p
            for x in inner.winfo_children(): x.destroy()
            try: entries = sorted(os.listdir("."), key=lambda x:(not os.path.isdir(x), x.lower()))
            except: entries = []
            for nm in entries:
                if nm.startswith("."): continue
                d = os.path.isdir(nm)
                sz = "" if d else f" ({os.path.getsize(nm)/1024:.0f}K)"
                l = tk.Label(inner, text=f"  {'[D]' if d else '[F]'} {nm}{sz}", font=(F,10),
                             bg=T["win"], fg=T["txt"], anchor="w")
                l.pack(fill=tk.X, ipady=3)
                l.bind("<Double-Button-1>", lambda e,n=nm,d=d: nav(os.path.join(p,n)) if d else s._open_f(n))
                l.bind("<Enter>", lambda e,l=l: l.config(bg=T["mhov"]))
                l.bind("<Leave>", lambda e,l=l: l.config(bg=T["win"]))
            stl.config(text=f"{len(entries)} items")
        en.bind("<Return>", lambda e: nav(pv.get()))
        bf = tk.Frame(w, bg=T["win"]); bf.pack(fill=tk.X, padx=8, pady=(0,4))
        tk.Button(bf, text="Up", font=(F,9), bg=T["btn"], fg=T["txt"], relief="flat",
                  command=lambda: nav(os.path.dirname(pv.get()))).pack(side=tk.LEFT, padx=2)
        tk.Button(bf, text="Home", font=(F,9), bg=T["btn"], fg=T["txt"], relief="flat",
                  command=lambda: nav(os.path.expanduser("~"))).pack(side=tk.LEFT, padx=2)
        nav()

    def _open_f(s, nm):
        p = os.path.join(s._exp_p, nm)
        if nm.endswith((".txt",".py",".md",".json",".csv",".log")):
            s.np(filepath=p)
        else:
            s._toast("Explorer", f"Cannot open {nm}")

    def term(s, silent=False):
        if not silent: s.start.withdraw()
        w, _ = s.win("Terminal", "680x440", key="term")
        s.menubar(w, {"File": [("Exit", w.destroy)],
                      "Edit": [("Copy", lambda: cs.event_generate("<<Copy>>"))]})
        inf = tk.Frame(w, bg="#0C0C0C")
        inf.pack(side=tk.BOTTOM, fill=tk.X, padx=8, pady=(0,8))
        tk.Label(inf, text="user@miniOS $ ", font=(M,11), bg="#0C0C0C", fg=T["acc"]).pack(side=tk.LEFT)
        ie = tk.Entry(inf, font=(M,11), bg="#0C0C0C", fg="white", insertbackground="white", relief="flat", bd=0)
        ie.pack(side=tk.LEFT, fill=tk.X, expand=True)
        cs = tk.Text(w, font=(M,11), bg="#0C0C0C", fg="#CCC", wrap=tk.NONE, state=tk.DISABLED)
        cs.pack(fill=tk.BOTH, expand=True, padx=8, pady=(8,0))
        sb = tk.Scrollbar(w, command=cs.yview, bg=T["win"], troughcolor=T["win"], relief="flat")
        cs.configure(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        cs.pack_forget()
        cs.pack(fill=tk.BOTH, expand=True, padx=8, pady=(8,0), before=inf)
        def pl(t=""):
            cs.config(state=tk.NORMAL); cs.insert(tk.END, t+"\n"); cs.config(state=tk.DISABLED); cs.see(tk.END)
        pl("MiniOS Terminal")
        pl("Type 'help' for commands.")
        pl("")
        for line in s.store.get("term_h", [])[-30:]: pl(line)
        ch = s.store.get("cmd_h", [])
        hi = [0]
        def run():
            c = ie.get().strip(); ie.delete(0, tk.END)
            pl(f"user@miniOS $ {c}")
            if not c: return
            ch.append(c); s.store.set("cmd_h", ch[-100:]); hi[0]=0
            if c.lower() in ("exit","quit"): w.destroy(); return
            if c.lower()=="cls":
                cs.config(state=tk.NORMAL); cs.delete("1.0",tk.END); cs.config(state=tk.DISABLED); return
            if c.lower()=="help":
                pl("dir, cd, pwd, echo, whoami, date, time, cls, help, history, exit"); return
            if c.lower()=="history":
                for i,h in enumerate(ch[-20:],1): pl(f"  {i:3d}  {h}"); return
            if c.lower()=="pwd": pl(os.getcwd()); return
            if c.lower()=="cd": pl(os.getcwd()); return
            if c.lower().startswith("cd "):
                try: os.chdir(c[3:]); pl(os.getcwd())
                except: pl("cd: not found")
                return
            if c.lower() in ("dir","ls"):
                for f in sorted(os.listdir("."))[:30]:
                    k = "DIR" if os.path.isdir(f) else "FIL"
                    pl(f"  {k}  {f}")
                return
            if c.lower().startswith("echo "): pl(c[5:]); return
            if c.lower()=="whoami": pl(os.getlogin()); return
            if c.lower()=="date": pl(datetime.now().strftime("%a %Y-%m-%d")); return
            if c.lower()=="time": pl(datetime.now().strftime("%H:%M:%S")); return
            try:
                r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=5)
                if r.stdout: pl(r.stdout.rstrip())
                if r.stderr: pl(r.stderr.rstrip())
            except subprocess.TimeoutExpired: pl("Timed out.")
            except Exception as e: pl(f"Error: {e}")
            h2 = s.store.get("term_h", []); h2.append(f"user@miniOS $ {c}")
            s.store.set("term_h", h2[-200:])
        ie.bind("<Return>", lambda e: run())
        ie.bind("<Up>", lambda e: (hi.__setitem__(0, min(hi[0]+1, len(ch))), ie.delete(0,tk.END), ie.insert(0, ch[-hi[0]])) if ch and hi[0]<len(ch) else None)
        cs.bind("<Button-1>", lambda e: ie.focus_set())
        w.update_idletasks()
        w.after(100, ie.focus_set)

    def paint(s, silent=False):
        if not silent: s.start.withdraw()
        w, _ = s.win("Paint", "580x420", key="paint")
        s._pc = s.store.get("pc", "#FFFFFF")
        s._pt = "pen"; s._ps = 2; s._pl = None; s._ph = []
        s.menubar(w, {
            "File": [("Clear", s._pclear)],
            "Edit": [("Undo", s._pundo)],
            "Color": [("White",lambda: s._pcol("#FFFFFF")),("Black",lambda: s._pcol("#000000")),
                      ("Red",lambda: s._pcol("#FF4444")),("Blue",lambda: s._pcol("#4488FF")),
                      ("Green",lambda: s._pcol("#44CC44"))],
        })
        cv = tk.Canvas(w, bg="#1A1A1A", cursor="crosshair", highlightthickness=0)
        cv.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)
        s._pcv = cv
        for st in s.store.get("p_strokes", []):
            cv.create_line(*st["c"], fill=st["col"], width=st.get("sz",2), capstyle="round")
        def op(e): s._pl = (e.x, e.y)
        def od(e):
            if s._pl:
                c = [s._pl[0], s._pl[1], e.x, e.y]
                cv.create_line(*c, fill=s._pc, width=s._ps, capstyle="round")
                s._ph.append("x")
                st = s.store.get("p_strokes", [])
                st.append({"c":c, "col":s._pc, "sz":s._ps})
                s.store.set("p_strokes", st[-300:])
            s._pl = (e.x, e.y)
        cv.bind("<ButtonPress-1>", op)
        cv.bind("<B1-Motion>", od)

    def _pclear(s):
        if hasattr(s, "_pcv"):
            s._pcv.delete("all"); s._ph = []; s.store.set("p_strokes", [])
    def _pundo(s):
        if hasattr(s, "_pcv") and s._ph:
            s._ph.pop()
            items = s._pcv.find_all()
            if items: s._pcv.delete(items[-1])
            st = s.store.get("p_strokes", [])
            if st: st.pop()
            s.store.set("p_strokes", st)
    def _pcol(s, c):
        s._pc = c; s.store.set("pc", c)

    def browser(s, silent=False):
        if not silent: s.start.withdraw()
        url = simpledialog.askstring("Browser", "Enter URL:", parent=s.root) or "https://google.com"
        if not url.startswith("http"):
            url = "https://" + url
        subprocess.Popen(["chromium-browser", url])

    def st(s, silent=False):
        if not silent: s.start.withdraw()
        w, _ = s.win("Settings", "480x380", key="st")
        tk.Label(w, text="Settings", font=(F,14,"bold"), bg=T["win"], fg=T["txt"]).pack(anchor="w", padx=20, pady=(16,8))
        tk.Label(w, text="Theme", font=(F,10), bg=T["win"], fg=T["dim"]).pack(anchor="w", padx=20)
        tk.Label(w, text=f"OS: MiniOS 11 (Endless buster)  |  Python {platform.python_version()}  |  {platform.system()}",
                 font=(F,10), bg=T["win"], fg=T["txt"]).pack(anchor="w", padx=20, pady=8)
        tk.Label(w, text=f"Storage: {SF}", font=(F,9), bg=T["win"], fg=T["dim"]).pack(anchor="w", padx=20)
        tk.Label(w, text=f"State size: {os.path.getsize(SF)/1024:.1f} KB" if os.path.exists(SF) else "No data yet",
                 font=(F,9), bg=T["win"], fg=T["dim"]).pack(anchor="w", padx=20, pady=4)

    def sticky(s, silent=False):
        if not silent: s.start.withdraw()
        w, _ = s.win("Sticky Notes", "260x260", key="stk")
        w.configure(bg="#FFF9C4")
        tx = tk.Text(w, font=(F,11), bg="#FFF9C4", fg="#333", insertbackground="black",
                     wrap=tk.WORD, relief="flat", padx=8, pady=8)
        tx.pack(fill=tk.BOTH, expand=True)
        sv = s.store.get("stk", "")
        if sv: tx.insert("1.0", sv)
        def asv(*a): s.store.set("stk", tx.get("1.0", tk.END).strip())
        tx.bind("<<Modified>>", asv)

    def clk(s, silent=False):
        if not silent: s.start.withdraw()
        w, _ = s.win("Clock", "300x200", key="clk")
        tl = tk.Label(w, text="", font=(M,28), bg=T["win"], fg=T["txt"])
        tl.pack(pady=20)
        dl = tk.Label(w, text="", font=(F,10), bg=T["win"], fg=T["dim"])
        dl.pack()
        def up():
            n = datetime.now()
            tl.config(text=n.strftime("%H:%M:%S"))
            dl.config(text=n.strftime("%A, %B %d, %Y"))
            tl.after(1000, up)
        up()

    def about(s, silent=False):
        if not silent: s.start.withdraw()
        w, _ = s.win("About", "450x180", key="ab")
        tk.Label(w, text="MiniOS 11 (Endless buster)", font=(F,18,"bold"), bg=T["win"], fg=T["acc"]).pack(pady=14)
        tk.Label(w, text="Windows 11 clone in Python/Tkinter", font=(F,9), bg=T["win"], fg=T["dim"]).pack()
        tk.Label(w, text="Zero dependencies. All state saved to disk.", font=(F,9), bg=T["win"], fg=T["dim"]).pack(pady=4)

    def rb(s):
        s.start.withdraw()
        w, _ = s.win("Recycle Bin", "350x250", key="rb")
        tk.Label(w, text="Recycle Bin is empty", font=(F,11), bg=T["win"], fg=T["dim"]).pack(pady=40)

try:
    root = tk.Tk()
    root.attributes("-topmost", True)
    sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
    root.geometry(f"{min(1280,sw)}x{min(720,sh)}")
    app = OS(root)
    root.attributes("-topmost", False)
    root.protocol("WM_DELETE_WINDOW", lambda: (app._save(), root.destroy()))
    root.mainloop()
except Exception:
    traceback.print_exc()
    input("Error. Press Enter to exit.")
