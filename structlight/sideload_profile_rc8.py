import numpy as np
exec(open('lug.py').read().split("def lug")[0])
def prof(F,delta,ss):
    Cn=(We-delta*le)+np.array([0,0,-0.025]); M,R,Fb=sol(F,delta); out=[]
    for s in ss:
        Q=P+s*le; Mq=np.cross(Cn-Q,F)
        if s<(N-P)@le: Mq=Mq+np.cross(N-Q,Fb*u)
        t=Mq@le; out.append(np.linalg.norm(Mq-t*le))
    return out
ss=[0,.02,.04,.06,.08,.1,.15,.2]
v=V(.151); F=np.array([0,.44*v,v]); print("side out paired full stroke:",[round(x) for x in prof(F,.151,ss)])
F=np.array([0,257,578.]); print("side out bound extended:",[round(x) for x in prof(F,0,ss)])
for Mall,name in ((103,'7075 16x1.5'),(144,'7075 17'),(203,'Ti STA'),(177,'Ti ann')):
    print(name,Mall)
