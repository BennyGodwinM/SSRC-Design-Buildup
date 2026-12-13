// shared canvas helpers (theme-aware)
const W={
 fit(c,h){const d=window.devicePixelRatio||1,w=c.clientWidth;c.width=w*d;c.height=h*d;c.style.height=h+'px';const x=c.getContext('2d');x.setTransform(d,0,0,d,0,0);return{x,w,h}},
 col(){return{tx:cssv('--tx'),mu:cssv('--mu'),bd:cssv('--bd'),bl:cssv('--bf'),am:cssv('--am'),c1:cssv('--c1'),c2:cssv('--c2'),c3:cssv('--c3'),c4:cssv('--c4'),c5:cssv('--c5'),sf:cssv('--sf')}},
 axes(x,o){const C=W.col();x.strokeStyle=C.bd;x.fillStyle=C.mu;x.font='10.5px "IBM Plex Mono",monospace';x.lineWidth=1;
  const{L,R,T,B,w,h,x0,x1,y0,y1,xt,yt,xl,yl,xf,yf}=o;const X=v=>L+(w-L-R)*(v-x0)/(x1-x0),Y=v=>T+(h-T-B)*(1-(v-y0)/(y1-y0));
  x.textAlign='right';for(const v of yt){x.beginPath();x.moveTo(L,Y(v));x.lineTo(w-R,Y(v));x.stroke();x.fillText((yf||String)(v),L-6,Y(v)+3)}
  x.textAlign='center';for(const v of xt){x.beginPath();x.moveTo(X(v),T);x.lineTo(X(v),h-B);x.strokeStyle=C.bd;x.stroke();x.fillText((xf||String)(v),X(v),h-B+14)}
  x.fillText(xl||'',(L+w-R)/2,h-4);x.save();x.translate(12,(T+h-B)/2);x.rotate(-Math.PI/2);x.fillText(yl||'',0,0);x.restore();return{X,Y}},
 isa(h){const T=h<11000?288.15-0.0065*h:216.65,p=h<11000?101325*Math.pow(T/288.15,5.25588):22632*Math.exp(-(h-11000)/6341.6);return{T,p,rho:p/(287.05*T),a:Math.sqrt(1.4*287.05*T)}},
 out(id,f){const e=document.getElementById(id);return v=>{e.textContent=f?f(v):v}}
};
