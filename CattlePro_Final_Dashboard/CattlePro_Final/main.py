import os, sqlite3, csv, hashlib, shutil
from datetime import date, datetime, timedelta
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(ROOT, "data")
os.makedirs(DATA_DIR, exist_ok=True)
DB = os.path.join(DATA_DIR, "cattlepro.db")
NAVY, BLUE, ORANGE = "#17263D", "#203653", "#EF852C"
BG, WHITE, MUTED = "#F3F6FB", "#FFFFFF", "#718096"

MODULES = {
    "Cattle": [("tag_no","Tag Number","text",1),("name","Name","text",0),("species","Species","choice: Cow,Buffalo,Calf,Other",1),("breed","Breed","text",0),("gender","Gender","choice: Male,Female",1),("dob","Date of Birth (YYYY-MM-DD)","date",0),("purchase_date","Purchase Date (YYYY-MM-DD)","date",0),("purchase_price","Purchase Price (₹)","number",0),("weight_kg","Weight (kg)","number",0),("lactation_no","Lactation Number","number",0),("status","Status","choice: Active,Sold,Dead",1),("notes","Notes","text",0)],
    "Milk": [("entry_date","Date (YYYY-MM-DD)","date",1),("tag_no","Cattle Tag Number","text",1),("session","Session","choice: Morning,Evening",1),("litres","Milk (litres)","number",1),("fat","Fat %","number",0),("snf","SNF %","number",0),("remarks","Remarks","text",0)],
    "Customers": [("name","Customer Name","text",1),("phone","Phone","text",0),("address","Address","text",0),("rate_per_litre","Rate per Litre (₹)","number",0),("opening_balance","Opening Balance (₹)","number",0),("notes","Notes","text",0)],
    "Sales": [("sale_date","Date (YYYY-MM-DD)","date",1),("customer","Customer","text",1),("litres","Quantity (litres)","number",1),("rate","Rate per Litre (₹)","number",1),("amount","Total Amount (₹)","number",0),("paid","Paid Amount (₹)","number",0),("notes","Notes","text",0)],
    "Expenses": [("expense_date","Date (YYYY-MM-DD)","date",1),("category","Category","choice: Feed,Veterinary,Salary,Electricity,Water,Transport,Maintenance,Other",1),("description","Description","text",1),("amount","Amount (₹)","number",1),("paid_to","Paid To","text",0),("notes","Notes","text",0)],
    "Feed Stock": [("item","Feed Item","text",1),("unit","Unit (kg/bag)","text",1),("quantity","Current Quantity","number",1),("reorder_level","Reorder Level","number",0),("unit_cost","Cost per Unit (₹)","number",0),("supplier","Supplier","text",0)],
    "Feed Usage": [("usage_date","Date (YYYY-MM-DD)","date",1),("item","Feed Item","text",1),("quantity","Quantity Used","number",1),("tag_no","Cattle Tag (optional)","text",0),("notes","Notes","text",0)],
    "Health": [("record_date","Date (YYYY-MM-DD)","date",1),("tag_no","Cattle Tag Number","text",1),("record_type","Record Type","choice: Vaccination,Doctor Visit,Treatment,Deworming",1),("details","Details","text",1),("next_due","Next Due Date (YYYY-MM-DD)","date",0),("cost","Cost (₹)","number",0),("vet_name","Veterinarian","text",0)],
    "Breeding": [("record_date","Date (YYYY-MM-DD)","date",1),("tag_no","Cattle Tag Number","text",1),("event","Event","choice: Heat,AI,Pregnancy,Calving",1),("expected_date","Expected Delivery Date","date",0),("result","Result / Details","text",0),("cost","Cost (₹)","number",0)],
    "Employees": [("name","Employee Name","text",1),("phone","Phone","text",0),("role","Role","text",0),("joining_date","Joining Date","date",0),("monthly_salary","Monthly Salary (₹)","number",0),("status","Status","choice: Active,Inactive",1)]
}

def db():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c

def setup():
    with db() as c:
        for table, fields in MODULES.items():
            defs=", ".join(f'"{f[0]}" TEXT' for f in fields)
            c.execute(f'CREATE TABLE IF NOT EXISTS "{table}" (id INTEGER PRIMARY KEY AUTOINCREMENT,{defs},created_at TEXT)')
        c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,username TEXT UNIQUE,password TEXT,role TEXT)")
        if not c.execute("SELECT id FROM users").fetchone():
            c.execute("INSERT INTO users(username,password,role) VALUES(?,?,?)",("admin",hashlib.sha256(b"admin123").hexdigest(),"Admin"))

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CattlePro | Advanced Farm Management")
        self.geometry("1450x900"); self.minsize(1120,700); self.configure(bg=BG)
        self.login()

    def login(self):
        panel=tk.Frame(self,bg=WHITE,padx=42,pady=36,highlightbackground="#DCE4EF",highlightthickness=1)
        panel.place(relx=.5,rely=.5,anchor="center")
        tk.Label(panel,text="CattlePro",bg=WHITE,fg=NAVY,font=("Segoe UI",28,"bold")).pack(anchor="w")
        tk.Label(panel,text="Advanced Cattle & Dairy Farm Management",bg=WHITE,fg=MUTED).pack(anchor="w",pady=(2,22))
        self.u=tk.StringVar(value="admin"); self.p=tk.StringVar()
        tk.Label(panel,text="Username",bg=WHITE,fg=BLUE).pack(anchor="w")
        ttk.Entry(panel,textvariable=self.u,width=38).pack(fill="x",ipady=6,pady=(4,12))
        tk.Label(panel,text="Password",bg=WHITE,fg=BLUE).pack(anchor="w")
        ent=ttk.Entry(panel,textvariable=self.p,show="*",width=38); ent.pack(fill="x",ipady=6,pady=(4,18)); ent.bind("<Return>",lambda e:self.signin())
        ttk.Button(panel,text="SIGN IN",command=self.signin).pack(fill="x",ipady=5)
        tk.Label(panel,text="Default login: admin / admin123",bg=WHITE,fg=MUTED,font=("Segoe UI",9)).pack(anchor="w",pady=(14,0))
    def signin(self):
        with db() as c: user=c.execute("SELECT * FROM users WHERE username=? AND password=?",(self.u.get().strip(),hashlib.sha256(self.p.get().encode()).hexdigest())).fetchone()
        if not user: messagebox.showerror("Login failed","Incorrect username or password."); return
        self.user=dict(user); self.build()

    def build(self):
        for w in self.winfo_children(): w.destroy()
        st=ttk.Style(); st.theme_use("clam")
        st.configure("Treeview",rowheight=31,font=("Segoe UI",9),background=WHITE,fieldbackground=WHITE,foreground=NAVY)
        st.configure("Treeview.Heading",background="#E7EDF5",foreground=NAVY,font=("Segoe UI",9,"bold"))
        st.configure("TButton",font=("Segoe UI",9,"bold"),padding=7)
        st.configure("TNotebook.Tab",padding=(13,9),font=("Segoe UI",9,"bold"))
        head=tk.Frame(self,bg=NAVY,height=70); head.pack(fill="x"); head.pack_propagate(False)
        tk.Label(head,text="CATTLEPRO",bg=NAVY,fg=WHITE,font=("Segoe UI",19,"bold")).pack(side="left",padx=22)
        tk.Label(head,text=f"Logged in: {self.user['username']}  |  {self.user['role']}",bg=NAVY,fg=WHITE).pack(side="right",padx=22)
        self.nb=ttk.Notebook(self); self.nb.pack(fill="both",expand=True,padx=14,pady=14)
        self.pages={}
        self.dashboard()
        for name in MODULES: self.module_page(name)
        self.reports_page()
        self.settings_page()
        self.refresh_dashboard()

    def dashboard(self):
        p=tk.Frame(self.nb,bg=BG); self.nb.add(p,text="  Dashboard  ")
        self.pages["Dashboard"]=p
        top=tk.Frame(p,bg=BG); top.pack(fill="x",padx=10,pady=(12,16))
        tk.Label(top,text="Farm Overview",bg=BG,fg=NAVY,font=("Segoe UI",22,"bold")).pack(side="left")
        tk.Label(top,text="Cattle health, milk production & farm finances",bg=BG,fg=MUTED,
                 font=("Segoe UI",9)).pack(side="left",padx=14,pady=(10,0))
        tk.Button(top,text="↻ Refresh",bg=BLUE,fg=WHITE,relief="flat",cursor="hand2",
                  padx=16,pady=8,command=self.refresh_dashboard).pack(side="right")
        self.kpis=tk.Frame(p,bg=BG); self.kpis.pack(fill="x",padx=4)
        self.alerts=tk.Frame(p,bg=WHITE,padx=20,pady=18,highlightbackground="#DCE4EF",highlightthickness=1)
        self.alerts.pack(fill="both",expand=True,padx=8,pady=18)

    def refresh_dashboard(self):
        if not hasattr(self,"kpis"): return
        for w in self.kpis.winfo_children(): w.destroy()
        with db() as c:
            active=c.execute("SELECT COUNT(*) FROM Cattle WHERE status='Active'").fetchone()[0]
            milk=c.execute("SELECT COALESCE(SUM(CAST(litres AS REAL)),0) FROM Milk WHERE entry_date=?",
                           (date.today().isoformat(),)).fetchone()[0]
            sales=c.execute("SELECT COALESCE(SUM(CAST(amount AS REAL)),0) FROM Sales").fetchone()[0]
            exp=c.execute("SELECT COALESCE(SUM(CAST(amount AS REAL)),0) FROM Expenses").fetchone()[0]
            pregnant=c.execute("SELECT COUNT(*) FROM Breeding WHERE event='Pregnancy'").fetchone()[0]
            due=c.execute("SELECT COUNT(*) FROM Health WHERE next_due<>'' AND next_due<=?",
                          ((date.today()+timedelta(days=7)).isoformat(),)).fetchone()[0]
        cards=[
            ("ACTIVE CATTLE",str(active),"Registered active animals",BLUE),
            ("TODAY'S MILK",f"{float(milk):,.2f} L","Total recorded production","#16845B"),
            ("TOTAL SALES",f"₹{float(sales):,.2f}","Recorded sales value","#D97706"),
            ("TOTAL EXPENSES",f"₹{float(exp):,.2f}","Recorded farm expenses","#C0392B"),
            ("PREGNANCY RECORDS",str(pregnant),"Recorded pregnancy events","#805AD5"),
            ("HEALTH DUE",str(due),"Due within next 7 days","#C0392B")
        ]
        for i,(title,value,sub,accent) in enumerate(cards):
            box=tk.Frame(self.kpis,bg=WHITE,padx=17,pady=16,highlightbackground="#DCE4EF",highlightthickness=1)
            box.grid(row=i//3,column=i%3,sticky="nsew",padx=6,pady=6)
            stripe=tk.Frame(box,bg=accent,width=4); stripe.pack(side="left",fill="y",padx=(0,13))
            body=tk.Frame(box,bg=WHITE); body.pack(side="left",fill="both",expand=True)
            tk.Label(body,text=title,bg=WHITE,fg=MUTED,font=("Segoe UI",8,"bold")).pack(anchor="w")
            tk.Label(body,text=value,bg=WHITE,fg=NAVY,font=("Segoe UI",20,"bold")).pack(anchor="w",pady=4)
            tk.Label(body,text=sub,bg=WHITE,fg=MUTED,font=("Segoe UI",8)).pack(anchor="w")
        for i in range(3): self.kpis.grid_columnconfigure(i,weight=1)
        for w in self.alerts.winfo_children(): w.destroy()
        tk.Label(self.alerts,text="Farm Attention Centre",bg=WHITE,fg=NAVY,
                 font=("Segoe UI",15,"bold")).pack(anchor="w")
        tk.Label(self.alerts,text="Operational reminders and quick checks",bg=WHITE,fg=MUTED,
                 font=("Segoe UI",9)).pack(anchor="w",pady=(3,14))
        with db() as c:
            low=c.execute('SELECT item,quantity,reorder_level FROM "Feed Stock" '
                          'WHERE CAST(quantity AS REAL)<=CAST(COALESCE(reorder_level,"0") AS REAL)').fetchall()
            health=c.execute("SELECT tag_no,details,next_due FROM Health WHERE next_due<>'' AND next_due<=? "
                             "ORDER BY next_due",((date.today()+timedelta(days=7)).isoformat(),)).fetchall()
        if not low and not health:
            tk.Label(self.alerts,text="✓ No low-stock or upcoming health reminders found.",
                     bg=WHITE,fg="#16845B",font=("Segoe UI",10,"bold")).pack(anchor="w",pady=8)
        for r in low:
            tk.Label(self.alerts,text=f"LOW STOCK  ·  {r['item']} — {r['quantity']} remaining "
                     f"(reorder at {r['reorder_level']})",bg=WHITE,fg="#C0392B",
                     font=("Segoe UI",9,"bold")).pack(anchor="w",pady=4)
        for r in health:
            tk.Label(self.alerts,text=f"HEALTH DUE  ·  {r['tag_no']} — {r['details']} ({r['next_due']})",
                     bg=WHITE,fg="#D97706",font=("Segoe UI",9,"bold")).pack(anchor="w",pady=4)
        tk.Label(self.alerts,text="Quick access: open any module tab to add, view, update or delete records.",
                 bg=WHITE,fg=BLUE,font=("Segoe UI",9,"bold")).pack(anchor="w",pady=(14,0))

    def module_page(self,name):
        p=tk.Frame(self.nb,bg=BG); self.nb.add(p,text=f"  {name}  "); self.pages[name]=p
        top=tk.Frame(p,bg=BG);top.pack(fill="x",pady=(8,10))
        tk.Label(top,text=name+" Management",bg=BG,fg=NAVY,font=("Segoe UI",19,"bold")).pack(side="left")
        search=tk.StringVar()
        ttk.Label(top,text="Search:").pack(side="right",padx=(8,3))
        se=ttk.Entry(top,textvariable=search,width=26);se.pack(side="right")
        wrap=tk.Frame(p,bg=WHITE,highlightbackground="#DCE4EF",highlightthickness=1);wrap.pack(fill="both",expand=True)
        cols=["id"]+[f[0] for f in MODULES[name]]
        tree=ttk.Treeview(wrap,columns=cols,show="headings")
        for col in cols:
            label="ID" if col=="id" else next(x[1] for x in MODULES[name] if x[0]==col)
            tree.heading(col,text=label);tree.column(col,width=100 if col=="id" else 145,minwidth=80)
        sy=ttk.Scrollbar(wrap,orient="vertical",command=tree.yview);sx=ttk.Scrollbar(wrap,orient="horizontal",command=tree.xview)
        tree.configure(yscrollcommand=sy.set,xscrollcommand=sx.set)
        tree.grid(row=0,column=0,sticky="nsew");sy.grid(row=0,column=1,sticky="ns");sx.grid(row=1,column=0,sticky="ew")
        wrap.grid_rowconfigure(0,weight=1);wrap.grid_columnconfigure(0,weight=1)
        bar=tk.Frame(p,bg=BG);bar.pack(fill="x",pady=10)
        tk.Button(bar,text="+ ADD NEW",bg=ORANGE,fg=WHITE,activebackground="#D97706",relief="flat",font=("Segoe UI",9,"bold"),padx=15,pady=9,command=lambda:self.form(name,tree)).pack(side="left",padx=(0,7))
        ttk.Button(bar,text="VIEW DETAILS",command=lambda:self.view(name,tree)).pack(side="left",padx=5)
        ttk.Button(bar,text="UPDATE SELECTED",command=lambda:self.update(name,tree)).pack(side="left",padx=5)
        tk.Button(bar,text="DELETE SELECTED",bg="#FCE8E6",fg="#B42318",relief="flat",font=("Segoe UI",9,"bold"),padx=12,pady=8,command=lambda:self.delete(name,tree)).pack(side="left",padx=5)
        ttk.Button(bar,text="EXPORT CSV",command=lambda:self.export(name)).pack(side="right")
        def reload(*args):
            tree.delete(*tree.get_children())
            with db() as c: rows=c.execute(f'SELECT * FROM "{name}" ORDER BY id DESC').fetchall()
            q=search.get().lower()
            for r in rows:
                vals=[r[x] for x in cols]
                if not q or q in " ".join(str(v or "") for v in vals).lower():tree.insert("","end",values=vals)
        search.trace_add("write",reload);tree.bind("<Double-1>",lambda e:self.update(name,tree))
        self.pages[name+"_reload"]=reload;reload()

    def selected(self,name,tree):
        s=tree.selection()
        if not s:messagebox.showwarning("Select record","Please select a record from the table first.");return None
        vals=tree.item(s[0],"values");return dict(zip(["id"]+[x[0] for x in MODULES[name]],vals))

    def form(self,name,tree,record=None):
        fields=MODULES[name]
        win=tk.Toplevel(self);win.title(("Update " if record else "Add New ")+name);win.geometry("620x720");win.configure(bg=BG);win.transient(self);win.grab_set()
        outer=tk.Frame(win,bg=BG,padx=22,pady=18);outer.pack(fill="both",expand=True)
        tk.Label(outer,text=("UPDATE " if record else "ADD NEW ")+name.upper(),bg=BG,fg=NAVY,font=("Segoe UI",18,"bold")).pack(anchor="w")
        tk.Label(outer,text="Complete the form and click Save Record.",bg=BG,fg=MUTED).pack(anchor="w",pady=(3,12))
        canvas=tk.Canvas(outer,bg=BG,highlightthickness=0);scroll=ttk.Scrollbar(outer,orient="vertical",command=canvas.yview)
        inner=tk.Frame(canvas,bg=BG);inner.bind("<Configure>",lambda e:canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0,0),window=inner,anchor="nw",width=535);canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side="left",fill="both",expand=True);scroll.pack(side="right",fill="y")
        vars={}
        for key,label,typ,required in fields:
            tk.Label(inner,text=label+("  *" if required else ""),bg=BG,fg=BLUE,font=("Segoe UI",9,"bold")).pack(anchor="w",pady=(7,2))
            default=(record.get(key,"") if record else (date.today().isoformat() if typ=="date" else ""))
            var=tk.StringVar(value=default or "");vars[key]=var
            if typ.startswith("choice:"):
                widget=ttk.Combobox(inner,textvariable=var,values=typ.split(":",1)[1].split(","),state="readonly")
            else:widget=ttk.Entry(inner,textvariable=var)
            widget.pack(fill="x",ipady=5)
        def save():
            data={k:v.get().strip() for k,v in vars.items()}
            missing=[label for key,label,typ,req in fields if req and not data[key]]
            if missing:messagebox.showwarning("Required fields","Please enter: "+", ".join(missing),parent=win);return
            for key,label,typ,req in fields:
                if typ=="number" and data[key]:
                    try:
                        if float(data[key])<0:raise ValueError()
                    except:messagebox.showwarning("Invalid value",label+" must be a valid non-negative number.",parent=win);return
            if name=="Sales" and not data["amount"]:
                data["amount"]=str(float(data["litres"])*float(data["rate"]))
            try:
                with db() as c:
                    if record:
                        sets=", ".join(f'"{k}"=?' for k in data)
                        c.execute(f'UPDATE "{name}" SET {sets} WHERE id=?',list(data.values())+[record["id"]])
                    else:
                        keys=list(data);quoted=",".join('"'+k+'"' for k in keys);marks=",".join("?" for _ in keys)
                        c.execute(f'INSERT INTO "{name}" ({quoted},created_at) VALUES ({marks},?)',list(data.values())+[datetime.now().isoformat(timespec="seconds")])
                win.destroy();self.pages[name+"_reload"]();self.refresh_dashboard()
                messagebox.showinfo("Saved","Record "+("updated" if record else "added")+" successfully.")
            except sqlite3.Error as e:messagebox.showerror("Database error",str(e),parent=win)
        buttons=tk.Frame(outer,bg=BG);buttons.pack(fill="x",pady=(10,0))
        tk.Button(buttons,text="SAVE RECORD",bg=ORANGE,fg=WHITE,relief="flat",font=("Segoe UI",9,"bold"),padx=18,pady=9,command=save).pack(side="left")
        ttk.Button(buttons,text="CANCEL",command=win.destroy).pack(side="left",padx=8)

    def update(self,name,tree):
        rec=self.selected(name,tree)
        if rec:self.form(name,tree,rec)

    def view(self,name,tree):
        rec=self.selected(name,tree)
        if not rec:return
        win=tk.Toplevel(self);win.title(name+" Details");win.geometry("520x600");win.configure(bg=WHITE)
        tk.Label(win,text=name+" Details",bg=WHITE,fg=NAVY,font=("Segoe UI",18,"bold")).pack(anchor="w",padx=22,pady=18)
        frame=tk.Frame(win,bg=WHITE);frame.pack(fill="both",expand=True,padx=22)
        for key,val in rec.items():
            label="Record ID" if key=="id" else next((x[1] for x in MODULES[name] if x[0]==key),key)
            row=tk.Frame(frame,bg=WHITE);row.pack(fill="x",pady=6)
            tk.Label(row,text=label,bg=WHITE,fg=MUTED,width=24,anchor="w").pack(side="left")
            tk.Label(row,text=str(val or "—"),bg=WHITE,fg=NAVY,wraplength=220,justify="left").pack(side="left")
        ttk.Button(win,text="Close",command=win.destroy).pack(anchor="e",padx=22,pady=18)

    def delete(self,name,tree):
        rec=self.selected(name,tree)
        if not rec:return
        label=rec.get("tag_no") or rec.get("name") or rec.get("item") or rec.get("id")
        if messagebox.askyesno("Confirm delete",f"Delete {name} record '{label}'?\nThis action cannot be undone."):
            with db() as c:c.execute(f'DELETE FROM "{name}" WHERE id=?',(rec["id"],))
            self.pages[name+"_reload"]();self.refresh_dashboard()
            messagebox.showinfo("Deleted","Record deleted successfully.")

    def export(self,name):
        path=filedialog.asksaveasfilename(defaultextension=".csv",initialfile=name.lower().replace(" ","_")+".csv",filetypes=[("CSV file","*.csv")])
        if not path:return
        with db() as c:rows=c.execute(f'SELECT * FROM "{name}"').fetchall()
        with open(path,"w",newline="",encoding="utf-8-sig") as f:
            w=csv.writer(f);w.writerow(["id"]+[x[0] for x in MODULES[name]])
            for r in rows:w.writerow([r["id"]]+[r[x[0]] for x in MODULES[name]])
        messagebox.showinfo("Export complete","CSV file exported successfully.")

    def reports_page(self):
        p=tk.Frame(self.nb,bg=BG);self.nb.add(p,text="  Reports  ")
        tk.Label(p,text="Farm Reports",bg=BG,fg=NAVY,font=("Segoe UI",20,"bold")).pack(anchor="w",padx=10,pady=15)
        self.report=tk.Text(p,bg=WHITE,fg=NAVY,font=("Consolas",10),relief="flat",padx=18,pady=18);self.report.pack(fill="both",expand=True,padx=8,pady=8)
        ttk.Button(p,text="Refresh Report",command=self.make_report).pack(anchor="w",padx=8,pady=8);self.make_report()
    def make_report(self):
        with db() as c:
            total=c.execute("SELECT COUNT(*) FROM Cattle").fetchone()[0];active=c.execute("SELECT COUNT(*) FROM Cattle WHERE status='Active'").fetchone()[0]
            milk=c.execute("SELECT COALESCE(SUM(CAST(litres AS REAL)),0) FROM Milk").fetchone()[0]
            sales=c.execute("SELECT COALESCE(SUM(CAST(amount AS REAL)),0) FROM Sales").fetchone()[0]
            paid=c.execute("SELECT COALESCE(SUM(CAST(paid AS REAL)),0) FROM Sales").fetchone()[0]
            expense=c.execute("SELECT COALESCE(SUM(CAST(amount AS REAL)),0) FROM Expenses").fetchone()[0]
        report=f"""CATTLEPRO FARM SUMMARY\nGenerated: {datetime.now():%d %b %Y %I:%M %p}\n\nHERD\nTotal cattle: {total}\nActive cattle: {active}\n\nMILK\nTotal milk recorded: {float(milk):,.2f} litres\n\nSALES\nTotal sales: ₹{float(sales):,.2f}\nReceived: ₹{float(paid):,.2f}\nOutstanding: ₹{float(sales)-float(paid):,.2f}\n\nEXPENSES & RESULT\nTotal expenses: ₹{float(expense):,.2f}\nSales less expenses: ₹{float(sales)-float(expense):,.2f}\n"""
        self.report.delete("1.0","end");self.report.insert("1.0",report)

    def settings_page(self):
        p=tk.Frame(self.nb,bg=BG);self.nb.add(p,text="  Settings & Backup  ")
        tk.Label(p,text="Settings & Backup",bg=BG,fg=NAVY,font=("Segoe UI",20,"bold")).pack(anchor="w",padx=10,pady=15)
        box=tk.Frame(p,bg=WHITE,padx=22,pady=22);box.pack(fill="x",padx=8)
        tk.Label(box,text="Database backup",bg=WHITE,fg=NAVY,font=("Segoe UI",13,"bold")).pack(anchor="w")
        ttk.Button(box,text="Create Database Backup",command=self.backup).pack(anchor="w",pady=10)
        tk.Label(box,text="Change password",bg=WHITE,fg=NAVY,font=("Segoe UI",13,"bold")).pack(anchor="w",pady=(20,8))
        self.newpw=ttk.Entry(box,show="*",width=35);self.newpw.pack(anchor="w",ipady=5)
        ttk.Button(box,text="Update Password",command=self.change_pw).pack(anchor="w",pady=10)
        tk.Label(box,text="Database: "+DB,bg=WHITE,fg=MUTED,wraplength=1000).pack(anchor="w",pady=12)
    def backup(self):
        dest=filedialog.asksaveasfilename(defaultextension=".db",initialfile=f"cattlepro_backup_{date.today():%Y%m%d}.db",filetypes=[("SQLite database","*.db")])
        if dest:
            try:shutil.copy2(DB,dest);messagebox.showinfo("Backup","Backup created successfully.")
            except Exception as e:messagebox.showerror("Backup failed",str(e))
    def change_pw(self):
        pw=self.newpw.get()
        if len(pw)<8:messagebox.showwarning("Password","Password must be at least 8 characters.");return
        with db() as c:c.execute("UPDATE users SET password=? WHERE id=?",(hashlib.sha256(pw.encode()).hexdigest(),self.user["id"]))
        self.newpw.delete(0,"end");messagebox.showinfo("Password","Password updated.")

if __name__=="__main__":
    setup()
    App().mainloop()
