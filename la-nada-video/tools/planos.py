"""tiempos de cada escena -> datos/planos.json"""
import sys,os,json;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/src');import escenas as E
json.dump(E.planos(),open(R+'/datos/planos.json','w'));print(E.planos())
