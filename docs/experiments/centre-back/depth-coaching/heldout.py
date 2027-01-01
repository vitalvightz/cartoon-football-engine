import sys,json
from coaching import ROOT,FAMILIES,fixture,run,lab
if __name__=='__main__':
    # New matched geometries, no earlier starts repeated and no outcome selection.
    q=[fixture(f,k) for f in FAMILIES for k in range(32,64)]
    lab.lib(); rows=lab.many([(run,x,False) for x in q]);(ROOT/(sys.argv[1]+'-heldout.json')).write_text(json.dumps(rows,separators=(',',':')));print(sys.argv[1],len(rows),'fresh starts')
