"""Chapter title cards for the merged film, one silent card before each episode. See merge.sh."""
import sys,json
TITLES=('The Book Inside You','Recipes and Bookmarks','The Reader','Typos and Family','Superpowers and Broken Words','Darwin’s Missing Page','AI Reads the Book','Editing the Book')
D=4.0
json.dump([dict(name=f'card{i+1}',start=i*D,dur=D,cues=[]) for i in range(len(TITLES))],open('timeline.json','w'))
sys.path.insert(0,'../../common')
from kit import *
def card(n):
    def scene(u,d,t,c):
        P=[dust(t),helixH(30,-3.1,-3,r=1.0,spin=u*.5)]
        lab=[T(f'CHAPTER {n}',W/2,360,46,GLD,A(u,.3)),T(TITLES[n-1],W/2,500,104,WHT,A(u,.6))]
        lab+=[T('●' if i==n-1 else '○',W/2+(i-(len(TITLES)-1)/2)*46,610,26,GLD if i==n-1 else SOFT,A(u,.9)) for i in range(len(TITLES))]
        return out(np.concatenate(P),[np.sin(u*.2)*.8,.2,lerp(19.5,18.5,u/d)],ap=1.6,bg=DARK,bloom=.25,lab=lab)
    return scene
S={f'card{i+1}':card(i+1) for i in range(len(TITLES))}
if __name__=='__main__':main(S)
