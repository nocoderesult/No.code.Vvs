"""aduce.py DOSAR: modelele și texturile din 017, plus cartonul cutiei. Licențele sunt în SURSE.md"""
import sys,os,runpy; V=os.path.dirname(os.path.abspath(__file__))+"/../../017-in-sticla/film/aduce.py"
s=open(V).read().replace('"tencuiala","Plaster001")','"tencuiala","Plaster001"),("carton","Cardboard002")'); assert "Cardboard002" in s; exec(compile(s,V,"exec"))
