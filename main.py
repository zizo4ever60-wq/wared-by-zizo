import json, os
import arabic_reshaper
from bidi.algorithm import get_display
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.checkbox import CheckBox
from kivy.core.clipboard import Clipboard
from kivy.core.window import Window
Window.size=(900,650)

def ar(t):
    try: return get_display(arabic_reshaper.reshape(str(t)))
    except: return str(t)

def load_json(name):
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),name)
    with open(p,encoding='utf-8') as f: return json.load(f)

def emoji_for(text):
    t=str(text).lower()
    if any(x in t for x in ['injection','syringe','ampoule','vial','حقن','أمبول','امبول','فيال']): return '💉'
    if any(x in t for x in ['syrup','suspension','solution','شراب','معلق','محلول']): return '🍯'
    if any(x in t for x in ['tablet','capsule','cap ','tab ','أقراص','اقراص','كبسول']): return '💊'
    if any(x in t for x in ['cream','ointment','lotion','gel','كريم','مرهم','جل']): return '🧴'
    if any(x in t for x in ['eye','قطرة عين','عين']): return '👁️'
    if any(x in t for x in ['ear','أذن','اذن']): return '👂'
    if any(x in t for x in ['baby','infant','طفل','رضع','بيبي']): return '🍼'
    if any(x in t for x in ['herb','plant','natural','عشب','أعشاب','اعشاب','طبيعي']): return '🪴'
    if any(x in t for x in ['lab','test','diagnostic','تحليل','معمل','تشخيص']): return '🧪'
    if any(x in t for x in ['patch','bandage','لاصقة','رباط']): return '🩹'
    if any(x in t for x in ['spray','بخاخ']): return '💨'
    if any(x in t for x in ['drops','قطرة']): return '💧'
    if any(x in t for x in ['powder','بودرة','مسحوق']): return '✨'
    return '💊'

class MedApp(App):
    def build(self):
        self.groups=load_json('groups.json')
        self.materials=load_json('materials.json')
        self.by_group={}
        for m in self.materials:
            g=str(m.get('group','')).strip()
            self.by_group.setdefault(g,[]).append(m)
        self.limit=None; self.current_group=None; self.checked=set()
        root=BoxLayout(orientation='vertical',padding=10,spacing=10)
        root.add_widget(Label(text='🏥 Medical Materials',font_name='Arial',size_hint_y=None,height=40))
        self.search=TextInput(hint_text='🔍 Search company...',font_name='Arial',multiline=False,size_hint_y=None,height=45)
        self.search.bind(text=self.on_search); root.add_widget(self.search)
        lim=BoxLayout(size_hint_y=None,height=45,spacing=5)
        for txt,val in [('All',None),('10',10),('20',20),('50',50)]:
            b=Button(text=txt,font_name='Arial'); b.bind(on_press=lambda x,v=val: self.set_limit(v)); lim.add_widget(b)
        root.add_widget(lim)
        self.list_layout=GridLayout(cols=1,size_hint_y=None,spacing=5)
        self.list_layout.bind(minimum_height=self.list_layout.setter('height'))
        scroll=ScrollView(); scroll.add_widget(self.list_layout); root.add_widget(scroll)
        btns=BoxLayout(size_hint_y=None,height=55,spacing=5)
        b1=Button(text='📋 Copy Selected',font_name='Arial'); b1.bind(on_press=self.copy_checked)
        b2=Button(text='📋 Copy All',font_name='Arial'); b2.bind(on_press=self.copy_all)
        btns.add_widget(b1); btns.add_widget(b2); root.add_widget(btns)
        self.show_groups(''); return root
    def set_limit(self,v):
        self.limit=v
        if self.current_group: self.show_materials(self.current_group)
    def on_search(self,i,text):
        if self.current_group is None: self.show_groups(text)
    def show_groups(self,query):
        self.current_group=None; self.list_layout.clear_widgets()
        for g in self.groups:
            name=str(g.get('group',''))
            if query.lower() in name.lower():
                cnt=len(self.by_group.get(name.strip(),[]))
                if cnt==0: continue
                b=Button(text=f"{name} ({cnt})",font_name='Arial',size_hint_y=None,height=50)
                b.bind(on_press=lambda x,n=name: self.show_materials(n)); self.list_layout.add_widget(b)
    def show_materials(self,group):
        self.current_group=group; self.checked=set(); self.list_layout.clear_widgets()
        items=self.by_group.get(group.strip(),[])
        if self.limit: items=items[:self.limit]
        for m in items:
            mat=m.get('material',''); desc=m.get('material description','')
            txt=f"{emoji_for(desc+' '+str(mat))} {mat} - {ar(desc)}"
            row=BoxLayout(size_hint_y=None,height=55,spacing=5)
            cb=CheckBox(size_hint_x=None,width=40); cb.bind(active=lambda c,a,mat=mat,desc=desc: self.toggle(c,a,mat,desc))
            row.add_widget(cb); row.add_widget(Label(text=txt,font_name='Arial',size_hint_x=0.9,halign='left',valign='middle'))
            self.list_layout.add_widget(row)
        back=Button(text='⬅ Back to companies',font_name='Arial',size_hint_y=None,height=50)
        back.bind(on_press=lambda x: self.show_groups('')); self.list_layout.add_widget(back)
    def toggle(self,cb,active,mat,desc):
        key=(str(mat),str(desc),str(desc))
        if active: self.checked.add(key)
        else: self.checked.discard(key)
    def fmt(self,items):
        lines=[]
        for code,mat,desc in items:
            e=emoji_for(desc+' '+mat)
            lines.append(f"{e} *{desc}*")
            lines.append("──────────────────")
        return "\n".join(lines)
    def copy_checked(self,btn):
        Clipboard.copy(self.fmt(list(self.checked)))
    def copy_all(self,btn):
        if not self.current_group: return
        items=self.by_group.get(self.current_group.strip(),[])
        if self.limit: items=items[:self.limit]
        lst=[(str(m.get('material','')),str(m.get('material description','')),str(m.get('material description',''))) for m in items]
        Clipboard.copy(self.fmt(lst))
if __name__=='__main__': MedApp().run()