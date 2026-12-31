#!/usr/bin/env python3
import tkinter as tk
from tkinter import filedialog, simpledialog
from datetime import datetime
import os, subprocess, json, platform, webbrowser

SF = os.path.join(os.path.expanduser("~"), ".minios_voidwor.json")
T = {"bg":"#C0C0C0","title":"#000080","desk":"#008080","txt":"#000000","inp":"#FFFFFF"}
F, M = "MS Sans Serif", "Courier"

class OS:
    def __init__(s, r):
        s.r = r; r.title("MiniOS 12 (Voidwor) - Chicago Edition"); r.configure(bg=T["desk"])
        s.d = json.load(open(SF)) if os.path.exists(SF) else {}
        s.dk = tk.Frame(r, bg=T["desk"]); s.dk.pack(fill=tk.BOTH, expand=True)
        for i,(ic,nm,fn) in enumerate([("[PC]","My Computer",s.exp),("[RB]","Recycle Bin",s.rb),("[NP]","Notepad",s.np)]):
            l = tk.Label(s.dk, text=ic+"\n"+nm, font=(F,9), bg=T["desk"], fg="#FFF", width=11); l.place(x=16, y=16+i*66); l.bind("<Double-Button-1>", lambda e,f=fn:f())
        tb = tk.Frame(r, bg=T["bg"], height=34, bd=2, relief=tk.RAISED); tb.pack(side=tk.BOTTOM, fill=tk.X); tb.pack_propagate(False)
        tk.Button(tb, text="[W] Start", font=(F,9,"bold"), bg=T["bg"], bd=2, relief=tk.RAISED, padx=8, command=s.tog).pack(side=tk.LEFT, padx=3, pady=2)
        s.tba = tk.Frame(tb, bg=T["bg"]); s.tba.pack(side=tk.LEFT, fill=tk.Y, padx=4)
        s.cl = tk.Label(tb, bg=T["bg"], font=(F,9), bd=2, relief=tk.SUNKEN, padx=8); s.cl.pack(side=tk.RIGHT, padx=4, pady=2); s.tick()
        s.st_m = tk.Toplevel(r); s.st_m.withdraw(); s.st_m.overrideredirect(True); s.st_m.configure(bg=T["bg"], bd=2, relief=tk.RAISED)
        apps = [("Notepad",s.np),("Calculator",s.calc),("Windows Explorer",s.exp),("MS-DOS Prompt",s.term),("Paint",s.paint),
                ("Internet Explorer",s.web),("Control Panel",s.cfg),("Sticky Notes",s.stk),("Date/Time",s.clk),("About MiniOS 12",s.abt)]
        for nm, fn in apps:
            tk.Button(s.st_m, text="  "+nm, font=(F,9), bg=T["bg"], relief=tk.FLAT, anchor="w", activebackground=T["title"], activeforeground="#FFF", command=fn).pack(fill=tk.X, ipady=1)
        tk.Button(s.st_m, text="  Shut Down...", font=(F,9,"bold"), bg=T["bg"], relief=tk.FLAT, anchor="w", command=lambda:(s.sv(),r.destroy())).pack(fill=tk.X, pady=(4,0))
        r.bind("<Escape>", lambda e: s.st_m.withdraw())

    def sv(s): json.dump(s.d, open(SF,"w"))
    def tick(s): s.cl.config(text=datetime.now().strftime("%m/%d/%y  %I:%M %p")); s.cl.after(1000, s.tick)
    def tog(s):
        if s.st_m.state()=="withdrawn":
            s.st_m.geometry("200x310+%d+%d" % (s.r.winfo_rootx()+4, s.r.winfo_rooty()+s.r.winfo_height()-346)); s.st_m.deiconify(); s.st_m.lift()
        else: s.st_m.withdraw()

    def win(s, t, sz="520x360"):
        s.st_m.withdraw(); w = tk.Toplevel(s.r); w.title(t); w.geometry(sz); w.configure(bg=T["bg"], bd=2, relief=tk.RAISED)
        bar = tk.Frame(w, bg=T["title"], height=24); bar.pack(fill=tk.X, padx=2, pady=2); bar.pack_propagate(False)
        tk.Label(bar, text=" "+t, bg=T["title"], fg="#FFF", font=(F,9,"bold")).pack(side=tk.LEFT)
        tb = tk.Button(s.tba, text=" "+t[:11]+" ", font=(F,8,"bold"), bg=T["bg"], bd=2, relief=tk.RAISED, command=lambda:(w.deiconify(),w.lift())); tb.pack(side=tk.LEFT, padx=2, pady=2)
        od = lambda: (tb.destroy(), s.sv(), w.destroy())
        tk.Button(bar, text="X", bg=T["bg"], bd=2, font=(F,8,"bold"), width=2, command=od).pack(side=tk.RIGHT, padx=1)
        tk.Button(bar, text="_", bg=T["bg"], bd=2, font=(F,8,"bold"), width=2, command=w.withdraw).pack(side=tk.RIGHT, padx=1)
        bar.bind("<ButtonPress-1>", lambda e: setattr(w,"_p",(e.x,e.y)))
        bar.bind("<B1-Motion>", lambda e: w.geometry("+%d+%d" % (w.winfo_x()+e.x-w._p[0], w.winfo_y()+e.y-w._p[1])))
        w.protocol("WM_DELETE_WINDOW", od); return w

    def np(s, fp=None):
        w = s.win("Notepad", "540x380"); bf = tk.Frame(w, bg=T["bg"]); bf.pack(fill=tk.X, padx=2)
        tx = tk.Text(w, font=(M,11), bg=T["inp"], relief=tk.SUNKEN, bd=2); tx.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        tx.insert("1.0", open(fp, errors="replace").read() if fp and os.path.exists(fp) else s.d.get("np",""))
        tx.bind("<KeyRelease>", lambda e: s.d.update({"np": tx.get("1.0", tk.END).strip()}))
        tk.Button(bf, text="Open", font=(F,8), bg=T["bg"], command=lambda:(p:=filedialog.askopenfilename()) and (tx.delete("1.0",tk.END),tx.insert("1.0",open(p,errors="replace").read()))).pack(side=tk.LEFT)
        tk.Button(bf, text="Save", font=(F,8), bg=T["bg"], command=lambda:(p:=filedialog.asksaveasfilename(defaultextension=".txt")) and open(p,"w").write(tx.get("1.0",tk.END))).pack(side=tk.LEFT)

    def calc(s):
        w = s.win("Calculator", "260x340"); dp = tk.Entry(w, font=(M,18), bg=T["inp"], bd=2, justify="right", relief=tk.SUNKEN); dp.pack(fill=tk.X, padx=8, pady=6); dp.insert(0,"0")
        def pr(c):
            v = dp.get(); dp.delete(0, tk.END)
            if c=="C": dp.insert(0,"0")
            elif c=="=":
                try: dp.insert(0, str(eval(v)))
                except: dp.insert(0,"Err")
            else: dp.insert(0, c if v=="0" and c not in ".+-*/" else v+c)
        for row in [["C","/","*","-"],["7","8","9","+"],["4","5","6","="],["1","2","3","0"]]:
            fr = tk.Frame(w, bg=T["bg"]); fr.pack(fill=tk.X, padx=8, pady=2)
            for b in row: tk.Button(fr, text=b, font=(F,11,"bold"), width=3, bg=T["bg"], bd=2, command=lambda c=b:pr(c)).pack(side=tk.LEFT, expand=True, padx=2, ipady=4)

    def exp(s):
        w = s.win("Windows Explorer", "560x380"); pv = tk.StringVar(value=os.path.expanduser("~"))
        tk.Entry(w, textvariable=pv, font=(M,10), bg=T["inp"], relief=tk.SUNKEN, bd=2).pack(fill=tk.X, padx=6, pady=4)
        lb = tk.Listbox(w, font=(F,9), bg=T["inp"], selectbackground=T["title"]); lb.pack(fill=tk.BOTH, expand=True, padx=6, pady=4)
        def nav(p):
            if os.path.isdir(p): os.chdir(p); pv.set(p)
            lb.delete(0, tk.END); lb.insert(tk.END, "..")
            for n in sorted(os.listdir(".")): lb.insert(tk.END, ("[D] " if os.path.isdir(n) else "[F] ") + n)
        lb.bind("<Double-Button-1>", lambda e: nav(os.path.dirname(pv.get())) if lb.get(tk.ACTIVE)==".." else (nav(os.path.join(pv.get(),lb.get(tk.ACTIVE)[4:])) if lb.get(tk.ACTIVE).startswith("[D] ") else s.np(os.path.join(pv.get(),lb.get(tk.ACTIVE)[4:]))))
        nav(pv.get())

    def term(s):
        w = s.win("MS-DOS Prompt", "600x380"); cs = tk.Text(w, font=(M,10), bg="#000", fg="#C0C0C0"); cs.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)
        inf = tk.Frame(w, bg="#000"); inf.pack(fill=tk.X, padx=4, pady=(0,4)); tk.Label(inf, text="C:\\VOIDWOR> ", font=(M,10), bg="#000", fg="#C0C0C0").pack(side=tk.LEFT)
        ie = tk.Entry(inf, font=(M,10), bg="#000", fg="#FFF", insertbackground="#FFF", bd=0); ie.pack(side=tk.LEFT, fill=tk.X, expand=True)
        pl = lambda t: (cs.insert(tk.END, t+"\n"), cs.see(tk.END)); pl("MiniOS 12 (Voidwor) [Version 12.0.950] - Type 'help' or 'backrooms'")
        def run(e):
            c = ie.get().strip(); ie.delete(0, tk.END); pl("C:\\VOIDWOR> "+c)
            if c=="help": pl("dir, cd, backrooms, cls, exit")
            elif c=="backrooms": pl("[v11 LOG] Endless buster has busted out of the BACKROOMS into MiniOS 12 (Voidwor)!")
            elif c=="cls": cs.delete("1.0", tk.END)
            elif c=="exit": w.destroy()
            elif c.startswith("cd "): os.chdir(c[3:]); pl(os.getcwd())
            elif c: r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=5); pl((r.stdout or r.stderr).rstrip())
        ie.bind("<Return>", run); ie.focus_set()

    def paint(s):
        w = s.win("Paint", "520x360"); s._pc = "#000"; s._pl = None; bf = tk.Frame(w, bg=T["bg"]); bf.pack(fill=tk.X, padx=4)
        cv = tk.Canvas(w, bg="#FFF", cursor="crosshair", relief=tk.SUNKEN, bd=2); cv.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)
        for col in ["#000","#F00","#00F","#008080","#FFF"]: tk.Button(bf, bg=col, width=2, command=lambda c=col:setattr(s,"_pc",c)).pack(side=tk.LEFT, padx=1)
        tk.Button(bf, text="Clear", font=(F,8), bg=T["bg"], command=lambda:cv.delete("all")).pack(side=tk.RIGHT)
        cv.bind("<ButtonPress-1>", lambda e: setattr(s,"_pl",(e.x,e.y)))
        cv.bind("<B1-Motion>", lambda e: (cv.create_line(s._pl,s._pl,e.x,e.y,fill=s._pc,width=2), setattr(s,"_pl",(e.x,e.y))))

    def web(s): u = simpledialog.askstring("Internet Explorer","Address:",parent=s.r); u and webbrowser.open(u if u.startswith("http") else "https://"+u)
    def cfg(s): tk.Label(s.win("Control Panel","400x200"), text="MiniOS 12 (Voidwor) - Chicago 95 Build\nPython %s (%s)\nState: %s" % (platform.python_version(), platform.system(), SF), font=(F,9), bg=T["bg"]).pack(pady=30)
    def stk(s): tx = tk.Text(s.win("Sticky Notes","220x220"), font=(F,10), bg="#FFFF88", wrap=tk.WORD); tx.pack(fill=tk.BOTH, expand=True); tx.insert("1.0", s.d.get("stk","")); tx.bind("<KeyRelease>", lambda e: s.d.update({"stk":tx.get("1.0",tk.END).strip()}))
    def clk(s): tl = tk.Label(s.win("Date/Time","240x130"), font=(M,18,"bold"), bg=T["bg"], fg=T["title"]); tl.pack(pady=24); up = lambda: tl.winfo_exists() and (tl.config(text=datetime.now().strftime("%I:%M:%S %p")), tl.after(1000,up)); up()
    def abt(s): tk.Label(s.win("About MiniOS 12","380x150"), text="MiniOS 12 (Voidwor)\nProject Chicago (Windows 95) Edition\nZero dependencies. All state saved to disk.", font=(F,9,"bold"), bg=T["bg"], fg=T["title"]).pack(pady=28)
    def rb(s): tk.Label(s.win("Recycle Bin","280x180"), text="Recycle Bin is empty.", font=(F,10), bg=T["bg"]).pack(pady=40)

root = tk.Tk(); root.geometry("%dx%d" % (min(1280,root.winfo_screenwidth()), min(720,root.winfo_screenheight())))
app = OS(root); root.protocol("WM_DELETE_WINDOW", lambda: (app.sv(), root.destroy())); root.mainloop()
