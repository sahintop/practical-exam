import sys;sys.path.insert(0,'/home/claude/r3d')
import sym,road
from lib import *
def sgn(k):
    f=empty();wh=mat('#ffffff',.45);A=lambda p,d,m,b=.03:prism(p,-d,.0,m,f,b,'y');red=mat('#e0263c',.4);bk=mat('#1d232a',.5)
    if k=='stop':A(road.octa(2.35),.16,wh,.05);A(road.octa(2.14),.24,red);text('STOP',1.42,wh,f,(0,-.26,-.02))
    if k=='park':A(rrect(-2.15,-2.15,2.15,2.15,.45),.16,wh,.05);A(rrect(-1.98,-1.98,1.98,1.98,.36),.24,mat('#1266c4',.4),.03);text('P',3.5,wh,f,(0,-.27,-.05))
    if k=='ask':A(circ(2.25),.16,wh,.06);A(circ(2.06),.24,mat('#f5a623',.4),.03);text('?',3.6,wh,f,(0,-.28,-.05))
    if k=='v30':A(circ(2.25),.2,red,.06);A(circ(1.62),.28,wh);text('30',2.0,bk,f,(0,-.31,-.03))
J={'rules':(lambda:sgn('stop'),5.5,(0,0,0)),'grund':(lambda:sgn('park'),5.5,(0,0,0)),'speed':(lambda:sgn('v30'),5.5,(0,0,0)),'ask':(lambda:sgn('ask'),5.5,(0,0,0)),'questions':(sym.tyre,10.6,(0,0,4.75)),'scenes':(sym.h_scenes,10.2,(.35,0,4.0))}
for k,(fn,o,c) in J.items():
    if sys.argv[1:] and k not in sys.argv[1:]:continue
    reset();setup(300,300,o,20,10,c,48,-35,.95,2.5);fn();render(f'/home/claude/r3d/out/ic_{k}.png')
