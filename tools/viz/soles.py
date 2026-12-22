"""How the soles of ten kinds of boot look. Only drawn: in the engine every
player has the same studs (``body.boot_parts``), so none gives an edge.

soles.py OUT.png    all ten from below

Each stud is (along from the heel, across towards the little toe, in foot
lengths; shape; degrees it is turned from pointing at the toes, + to the little
toe). Read off photos of the soles of popular firm-ground boots; where a photo
hid the heel its four studs are an estimate. Those that hung over the edge of
the engine's boot, which is narrower at the toes, are moved in by up to 16 mm."""
import sys,os,math,random; sys.path[:0]=[os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from body import boot_parts, ankle_height, FOOT, ANKLE_FROM_HEEL, FIRST_MTP, STUDS

_HEEL=((.085,.073,'round',0),(.09,-.08,'round',0),(.22,.09,'round',0),(.235,-.06,'round',0))
_BLADES=((.077,.068,'blade',15),(.083,-.083,'blade',-15),(.23,.075,'blade',20),(.235,-.075,'blade',-20))
SOLES=dict(
    arrows=((.907,.045,'chevron',25),(.95,-.06,'chevron',-10),(.843,.115,'chevron',30),(.86,-.115,'chevron',-30),       # Nike Mercurial Vapor
            (.66,.12,'chevron',30),(.69,-.11,'chevron',-30),(.082,.08,'blade',30),(.09,-.08,'blade',-30),(.22,.06,'blade',35),(.255,-.07,'blade',-35)),
    ring=tuple((round(.775+.125*math.cos(math.radians(g)),3),round(.135*math.sin(math.radians(g)),3),'blade',g+90) for g in (28,-28,85,-85,180))     # Nike Phantom GX
         +((.60,.115,'blade',60),(.61,-.09,'blade',-60),*_BLADES),
    dots=((.922,.033,'chevron',10),(.95,-.06,'chevron',-10),(.83,.125,'round',0),(.83,-.13,'round',0),(.70,.14,'round',0),(.69,-.12,'round',0),      # Nike Tiempo Legend
          (.74,.015,'blade',90),(.57,.125,'round',0),(.59,-.075,'round',0),*_HEEL),
    triangles=((.91,.043,'triangle',20),(.938,-.12,'triangle',-20),(.925,-.036,'triangle',0),(.764,.12,'round',0),(.764,-.013,'triangle',0),       # adidas F50
               (.779,-.14,'round',0),(.596,.11,'round',0),(.625,-.081,'round',0),(.076,.064,'blade',10),(.083,-.08,'blade',-10),(.226,.071,'blade',25),(.229,-.077,'blade',-10)),
    wedges=((.91,.041,'triangle',30),(.94,-.12,'triangle',-30),(.766,0.,'triangle',0),(.756,.13,'triangle',20),(.775,-.134,'triangle',-20),           # adidas Predator
            (.594,.113,'triangle',30),(.613,-.087,'triangle',-30),*_BLADES),
    classic=((.938,.036,'round',0),(.938,-.105,'round',0),(.854,.096,'round',0),(.812,-.123,'round',0),(.737,.126,'round',0),(.773,0.,'round',0),    # adidas Copa Mundial
             (.681,-.075,'round',0),(.618,.12,'round',0),(.244,.078,'round',0),(.259,-.04,'round',0),(.092,.063,'round',0),(.11,-.06,'round',0)),
    crescents=((.91,.068,'round',0),(.94,-.095,'round',0),(.783,.131,'round',0),(.778,-.116,'round',0),(.786,.018,'chevron',0),                       # adidas Copa Pure
               (.549,.13,'chevron',40),(.626,-.059,'chevron',-40),*_HEEL),
    fins=((.898,.055,'triangle',60),(.94,-.09,'triangle',-60),(.768,.118,'triangle',60),(.77,-.13,'triangle',-60),(.73,.01,'triangle',180),                # Puma Future
          (.57,.125,'triangle',60),(.60,-.08,'triangle',-60),*_HEEL),
    spears=((.91,.045,'chevron',15),(.945,-.085,'chevron',-15),(.783,.125,'chevron',15),(.80,-.13,'chevron',-15),(.75,.0,'chevron',0),                   # Puma Ultra
            (.59,.12,'chevron',15),(.63,-.085,'chevron',-15),(.087,.048,'chevron',0),(.092,-.06,'chevron',0),(.23,.075,'chevron',0),(.235,-.07,'chevron',0)),
    forked=((.895,.06,'chevron',20),(.955,-.066,'chevron',-20),(.788,.018,'chevron',0),(.765,.128,'chevron',25),(.806,-.094,'chevron',-10),            # New Balance Furon
            (.614,.13,'chevron',25),(.65,-.066,'chevron',-20),(.074,.04,'chevron',180),(.076,-.065,'chevron',180),(.176,.078,'chevron',180),(.278,.084,'chevron',180),(.236,-.078,'chevron',180)))
# Lines each shape's tip runs along, from its middle: (ahead, across) in m, pointing at the toes.
SHAPES=dict(round=(((0.,0.),(0.,0.)),),blade=(((-.007,0.),(.007,0.)),),
            chevron=(((.007,0.),(-.005,.007)),((.007,0.),(-.005,-.007))),
            triangle=(((.007,0.),(-.005,.005)),((.007,0.),(-.005,-.005)),((-.005,.005),(-.005,-.005))))
TIP,ROOT=dict(round=.005,blade=.003,chevron=.0028,triangle=.003),.0015     # radii (m), and how much wider it is where it leaves the plate


def sole_of(key):
    """The boots a player wears, the same all match."""
    return random.Random(f'{key}:boots').choice(sorted(SOLES))


def studs(name,height,side):
    """[(moves with the toes, [(one end, the other, radius there, and there)])] of each stud, in the foot frame of ``boot_parts``."""
    fl,out,sole=FOOT*height,1. if side=='left' else -1.,-ankle_height(height); all_=[]
    for at,across,shape,turn in SOLES[name]:
        c,s=math.cos(math.radians(turn)),math.sin(math.radians(turn)); r=TIP[shape]; bars=[]
        put=lambda p,z: ((at-ANKLE_FROM_HEEL)*fl+c*p[0]-s*p[1],out*(across*fl+s*p[0]+c*p[1]),z)
        for a,b in SHAPES[shape]:
            low,mid,top=sole-STUDS+r,sole-STUDS/2,sole+.002
            bars+=[(put(a,low),put(b,low),r,r),(put(a,mid),put(b,mid),r+ROOT/2,r+ROOT/2),(put(a,top),put(b,top),r+ROOT,r+ROOT)]
            bars+=[(put(p,low),put(p,top),r,r+ROOT) for p in {a,b}]
        all_.append((at>FIRST_MTP,bars))
    return all_


def plate(height,side):
    """[(moves with the toes, bar)] that close the sole between the engine's bars, as a boot's plate does."""
    fl,out,sole=FOOT*height,1. if side=='left' else -1.,-ankle_height(height); r=.012
    return [(at>FIRST_MTP,(((at-ANKLE_FROM_HEEL)*fl,out*-.10*fl,sole+r),((at-ANKLE_FROM_HEEL)*fl,out*.09*fl,sole+r),r,r)) for at in (.60,.63,.66,.69,.725,.755,.785,.815,.845,.875)]


def worn(boot,name,height,side):
    """The studs of a posed boot (its engine parts, in order), as [(one end, the other, radius, radius)] in the world, and its plate likewise."""
    import numpy as np
    from physics_clock import on_bone
    rows=boot_parts(height,side); bars=[]
    def fit(toes):
        """How the plate, or its toes, lie: the turn and shift that take the unposed parts there."""
        pick=[n for n,row in enumerate(rows) if bool(row[3])==toes]
        A=np.array([end for n in pick for end in rows[n][:2]]); B=np.array([on_bone(boot[n],s) for n in pick for s in (1.,-1.)])
        a,b=A.mean(0),B.mean(0); u,_,v=np.linalg.svd((A-a).T@(B-b)); turn=v.T@np.diag((1.,1.,np.linalg.det(v.T@u.T)))@u.T
        return lambda p: tuple(turn@(np.array(p)-a)+b)
    lies={toes:fit(toes) for toes in (False,True)}
    for toes,stud in studs(name,height,side): bars+=[(lies[toes](a),lies[toes](b),r,q) for a,b,r,q in stud]
    return bars,[(lies[toes](a),lies[toes](b),r,q) for toes,(a,b,r,q) in plate(height,side)]


def sheet(path):
    import numpy as np
    from PIL import Image,ImageDraw,ImageFont
    F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22); W,H,sc=300,620,1900; page=Image.new('RGB',(5*W,2*H),'white')
    X,Y=np.meshgrid((np.arange(W)-W/2)/sc,(H*.70-np.arange(H))/sc); light=np.array((-.4,.45,.8)); light/=np.linalg.norm(light)
    for k,name in enumerate(SOLES):
        im=np.full((H,W,3),255.); deep=np.full((H,W),-9.)
        parts=[(a,b,r,r,(205,214,226)) for a,b,r,_,stud in boot_parts(1.8,'left') if not stud]+[(*bar,(205,214,226)) for _,bar in plate(1.8,'left')]+[(*bar,(214,62,44)) for _,bars in studs(name,1.8,'left') for bar in bars]
        for a,b,r,q,col in parts:
            for s in np.linspace(0,1,1+int(math.dist(a,b)/(.08*min(r,q)))):
                x,y,z=(u+(v-u)*s for u,v in zip(a,b)); R=r+(q-r)*s; i,j=int(W/2+y*sc),int(H*.70-x*sc); w=int(R*sc)+2; at=np.s_[max(0,j-w):j+w+1,max(0,i-w):i+w+1]
                dx,dy=X[at]-y,Y[at]-x; d=R*R-dx*dx-dy*dy; m=d>0; h=np.sqrt(d,where=m,out=np.zeros_like(d)); m&=h-z>deep[at]; deep[at][m]=(h-z)[m]
                im[at][m]=(.4+.6*np.clip((np.stack((dx,dy,h),-1)[m]/R)@light,0,1))[:,None]*col
        tile=Image.fromarray(im.astype('uint8')); ImageDraw.Draw(tile).text((10,8),name,fill='black',font=F); page.paste(tile,(k%5*W,k//5*H))
    page.save(path)


if __name__=='__main__': sheet(sys.argv[1])
