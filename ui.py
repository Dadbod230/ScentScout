import tkinter as tk
from tkinter import ttk,messagebox
import webbrowser
from urllib.parse import urlencode
from store import FIELDS,validate,load,save,unit_price

def run(path):
    root=tk.Tk(); root.title('ScentScout | Built with Appy.py'); root.geometry('1100x720'); root.configure(bg='#143b32')
    try: rows=load(path)
    except Exception as e: messagebox.showerror('Cannot load wishlist',str(e)); root.destroy(); return
    style=ttk.Style(); style.theme_use('clam'); style.configure('Treeview',rowheight=27); style.configure('TButton',padding=6)
    tk.Label(root,text='ScentScout',font=('Arial',26,'bold'),bg='#143b32',fg='#f5dfae').pack(pady=(12,0))
    tk.Label(root,text='Try first. Buy smart.  |  Built with Appy.py',bg='#143b32',fg='white').pack(pady=(0,12))
    frame=ttk.Frame(root,padding=12); frame.pack(fill='both',expand=True,padx=12,pady=(0,12))
    fields={k:tk.StringVar() for k in FIELDS}; fields['status'].set('Untested')
    labels=['Fragrance','Retailer / location','Price (USD)','Bottle (mL)','Concentration','Tester availability / location','Sampling verdict','Return policy','Notes / scent impressions','Product URL']
    for i,(k,label) in enumerate(zip(FIELDS,labels)):
        y=i//2; x=(i%2)*2; ttk.Label(frame,text=label).grid(row=y,column=x,sticky='w',padx=4,pady=4)
        w=ttk.Combobox(frame,textvariable=fields[k],values=('Untested','Approved','Rejected'),state='readonly') if k=='status' else ttk.Entry(frame,textvariable=fields[k]); w.grid(row=y,column=x+1,sticky='ew',padx=4)
    frame.columnconfigure(1,weight=1); frame.columnconfigure(3,weight=1)
    search=tk.StringVar(); filt=tk.StringVar(value='All'); selected=[None]
    bar=ttk.Frame(frame); bar.grid(row=6,column=0,columnspan=4,sticky='ew',pady=8)
    ttk.Label(bar,text='Search').pack(side='left'); ttk.Entry(bar,textvariable=search).pack(side='left',padx=5); ttk.Combobox(bar,textvariable=filt,values=('All','Untested','Approved','Rejected'),state='readonly',width=12).pack(side='left')
    cols=('fragrance','retailer','concentration','price','ml','unit','status','tester'); tree=ttk.Treeview(frame,columns=cols,show='headings',selectmode='browse'); tree.grid(row=7,column=0,columnspan=4,sticky='nsew'); frame.rowconfigure(7,weight=1)
    for k,title,width in zip(cols,('Fragrance','Retailer','Type','USD','mL','USD/mL','Verdict','Tester'),(155,155,95,65,55,75,90,170)): tree.heading(k,text=title); tree.column(k,width=width,minwidth=40)
    tree.tag_configure('Approved',foreground='#176a40'); tree.tag_configure('Rejected',foreground='#a32332')
    def refresh(*_):
        tree.delete(*tree.get_children()); q=search.get().lower()
        for i,r in sorted(enumerate(rows),key=lambda p:unit_price(p[1])):
            if q not in ' '.join(r.values()).lower() or (filt.get()!='All' and r['status']!=filt.get()): continue
            tree.insert('', 'end',iid=str(i),values=[r[k] if k!='unit' else f'{unit_price(r):.2f}' for k in cols],tags=(r['status'],))
    def clear():
        selected[0]=None
        for k,v in fields.items(): v.set('Untested' if k=='status' else '')
        tree.selection_remove(*tree.selection())
    def pick(_):
        if not tree.selection(): return
        i=int(tree.selection()[0]); selected[0]=i
        for k,v in fields.items(): v.set(rows[i][k])
    def commit(delete=False):
        try:
            new=rows.copy(); i=selected[0]
            if delete:
                if i is None or not messagebox.askyesno('Delete','Delete selected offer?'): return
                new.pop(i)
            else:
                r=validate({k:v.get() for k,v in fields.items()})
                if i is None: new.append(r)
                else: new[i]=r
            save(path,new); rows[:]=new; clear(); refresh()
        except Exception as e: messagebox.showerror('Cannot save',str(e))
    buttons=ttk.Frame(frame); buttons.grid(row=8,column=0,columnspan=4,sticky='ew',pady=10)
    for label,fn in [('Save offer',commit),('New offer',clear),('Delete',lambda:commit(True)),('Open product',lambda:webbrowser.open(fields['url'].get()) if fields['url'].get().startswith(('https://','http://')) else None),('Find testers',lambda:webbrowser.open('https://www.google.com/maps/search/?'+urlencode({'api':1,'query':fields['fragrance'].get()+' perfume testers '+fields['retailer'].get()})))]: ttk.Button(buttons,text=label,command=fn).pack(side='left',padx=3)
    ttk.Label(frame,text='Prices and tester availability are manually recorded, not verified live. Compare matching fragrances and concentrations.').grid(row=9,column=0,columnspan=4,sticky='w')
    tree.bind('<<TreeviewSelect>>',pick); search.trace_add('write',refresh); filt.trace_add('write',refresh); refresh(); root.mainloop()
