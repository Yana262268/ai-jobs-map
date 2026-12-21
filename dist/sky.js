// TieAi's rooftop. All coordinates live on a 2D pixel grid.
window.paintSky = function(dark) {
const canvas=document.getElementById('sky'), g=canvas.getContext('2d');
const width=canvas.width=540, height=canvas.height=116;
const sky=dark?'#331764':'#eae2ff', white='#fff', ink='#341367', blue='#782deb';
let seed=163;
function rand(n){seed=(seed*16807)%2147483647;return Math.floor(seed/2147483647*n)}
const evening={'#d8c6ff':'#4a2985','#ceb8ff':'#442577','#ede6ff':'#7b57c5','#c0a2ff':'#5932a1','#b490fe':'#442381','#ded0ff':'#aa85fe','#9d6cf8':'#6f37d9','#814ae4':'#5425aa','#c4aaff':'#af8dfe','#d5c2ff':'#ffd08a','#bb9eff':'#ac97fe','#854aee':'#5223a5','#6d2ed2':'#3b167e','#341367':'#230b48'};
function rect(x,y,w,h,c){g.fillStyle=dark?(evening[c]||c):c;g.fillRect(Math.round(x),Math.round(y),Math.round(w),Math.round(h))}
function line(x,y,X,Y,c,b=1){let n=Math.max(Math.abs(X-x),Math.abs(Y-y),1);for(let i=0;i<=n;i++)rect(x+(X-x)*i/n,y+(Y-y)*i/n,b,b,c)}
function poly(points,c){
 const p=points.map((a,i)=>[a,points[(i+1)%points.length]]);
 for(let y=0;y<height;y++){
 const x=p.filter(([[,a],[,b]])=>y>=Math.min(a,b)&&y<Math.max(a,b)).map(([[a,b],[u,v]])=>Math.round(a+(y-b)*(u-a)/(v-b))).sort((a,b)=>a-b);
 for(let i=0;i<x.length;i+=2)rect(x[i],y,x[i+1]-x[i],1,c)
 }
}
function cloud(x,y,s,shade,lit){
 let chunks=[[0,2,64],[4,5,53],[10,8,39],[14,10,17],[19,14,11],[24,18,17],[27,21,11],[30,22,6],[39,16,4],[42,11,4],[49,6,5],[57,3,4]];
 for(let [a,b,w] of chunks)rect(x+a*s,y-b*s,w*s,b*s,lit);
 for(let [a,b,w] of [[-6,1,22],[0,3,16],[7,4,12],[13,6,5],[17,9,7],[20,12,5],[22,14,4],[25,16,4],[25,9,6],[29,7,7],[34,4,8],[40,3,3],[45,1,5]])rect(x+a*s,y-b*s,w*s,b*s,shade);
 rect(x-12*s,y-1,4*s,1,lit);rect(x+61*s,y+2,9*s,1,lit)
}
rect(0,0,width,height,sky);
for(let [x,y,s] of [[490,45,1.4],[423,25,.48],[268,39,.58],[300,67,1.15],[360,65,.5],[215,106,.85],[2,118,.68],[479,85,1.4],[393,78,1.3]])cloud(x,y,s,dark?'#391b6f':'#dfd1ff',dark?'#462484':white)
function star(x,y,c,s=2){rect(x-s,y,2*s+1,1,c);rect(x,y-s,1,2*s+1,c);if(s>2)rect(x-1,y-1,3,3,c)}
for(let [x,y,s,c] of [[313,21,2,white],[287,60,3,white],[345,16,1,blue],[431,35,2,blue],[511,12,2,white],[266,23,2,'#ac89fe'],[388,13,3,white],[491,24,1,blue],[368,47,2,'#a97ef9'],[333,47,2,white],[517,60,3,white],[276,53,1,blue],[457,9,1,'#a374f8']])star(x,y,c,s)
function block(x,y,w,light,shade,window,style){
 let edge=Math.ceil(w*.32);
 rect(x,y,w,121-y,light);rect(x+w-edge,y,edge,120-y,shade);
 if(style%2){rect(x+2,y-2,Math.floor(w*.44),2,light);rect(x+Math.floor(w*.44),y-2,2,2,shade)}
 if(style===1){rect(x+2,y-7,1,7,light);rect(x+4,y-5,1,5,light)}
 for(let a=x+2;a<x+w-edge-1;a+=style===3?2:3){
 if(style===3)rect(a,y+2,1,120-y,window);
 else for(let b=y+2;b<height;b+=4)if(rand(4))rect(a,b,style===2?2:1,2,rand(8)?window:light)
 }
 for(let b=y+3;b<height;b+=4)if(rand(4))rect(x+w-edge+1,b,Math.max(1,edge-2),1,light)
}
for(let x=232;x<540;){let w=rand(10)+6;block(x,Math.max(69,118-(x-225)*.39)+rand(20)-9,w,'#d8c6ff','#ceb8ff','#ede6ff',rand(4));x+=w-1}
for(let x=284;x<540;){let w=rand(13)+6;block(x,Math.max(79,117-(x-277)*.34)+rand(18)-8,w,'#c0a2ff','#b490fe','#ded0ff',rand(4));x+=w+rand(3)-2}
// Skyline spires
let mid='#9d6cf8',hi='#c4aaff',deep='#814ae4';
function sphere(x,y,r){
 for(let a=-r;a<=r;a++){
 let w=Math.round(Math.sqrt((r+.1)**2-a*a))
 rect(x-w,y+a,w*2+1,1,deep);rect(x-w,y+a,Math.floor(w*1.48),1,mid);
 if(a<1)rect(x-w+1,y+a,Math.ceil(w*.6),1,hi);
 }
 rect(x-r,y,2*r+1,1,'#e4daff');
}
rect(392,23,1,37,mid);rect(391,32,3,20,mid);rect(390,41,5,4,deep);
for(let x of [388,392,396]){rect(x,46,2,53,mid);rect(x,50,1,39,hi)}
line(389,77,377,110,mid,3);line(396,77,408,110,mid,3);
sphere(392,52,6);sphere(392,80,10);sphere(392,38,2);
rect(386,58,13,2,mid);rect(389,64,8,1,deep);rect(391,28,3,1,white);
poly([[410,105],[410,60],[415,52],[417,40],[424,43],[421,63],[424,105]],mid);
poly([[410,104],[410,60],[415,52],[417,40],[419,41],[415,62],[417,104]],hi);
for(let y=46;y<94;y+=3)rect(417,y,5,1,'#e5dbff');
block(363,67,14,mid,deep,hi,3);rect(365,62,9,5,mid);rect(367,58,5,5,mid);rect(368,53,1,6,mid)
block(341,78,15,'#a881f8',mid,'#d8c5ff',2);
block(522,61,22,mid,deep,hi,3);
poly([[516,94],[516,53],[534,40],[534,94]],'#ad83fe');poly([[528,45],[534,40],[534,94],[528,94]],deep);
for(let i=0;i<5;i++)rect(518+i*2,53-i*1.5,1,39,hi);
for(let x=286;x<540;){let w=rand(14)+9;block(x,Math.max(88,118-(x-282)*.4)+rand(17)-4,w,mid,deep,'#d5c2ff',rand(4));x+=w+rand(3)}
for(let x=335;x<540;){let w=rand(18)+10;block(x,101+rand(12),w,'#854aee','#6d2ed2','#bb9eff',rand(4));x+=w+rand(2)}
// Contrail and folded plane
let t=0;
function trace(a,b,c,d){
 let prev=a;
 for(let i=1;i<=220;i++){
 let u=i/220,v=1-u,pt=[0,1].map(k=>v**3*a[k]+3*v*v*u*b[k]+3*v*u*u*c[k]+u**3*d[k]);
 t+=Math.hypot(pt[0]-prev[0],pt[1]-prev[1]);if(t%6<3.3)rect(...pt,1,1,'#884bee');prev=pt;
 }
}
trace([256,74],[277,72],[322,45],[310,37]);trace([310,37],[295,26],[300,72],[358,34]);
poly([[338,27],[382,14],[365,40],[357,34],[352,40],[351,33]],'#681ddd');
poly([[338,27],[381,14],[352,33]],'#9760f8');
poly([[355,32],[381,14],[365,40]],'#823bf6');
poly([[352,32],[380,15],[355,33],[352,40]],white);line(340,26,379,14,'#ad84f9');
// Rooftop
rect(427,98,115,20,'#47198f');rect(424,95,117,6,ink);rect(427,95,115,3,'#a46cf8');rect(427,95,115,1,'#cdb8ff');
for(let i=0;i<14;i++){rect(428+9*i,102,7,16,'#6024c2');rect(429+9*i,104,1,15,'#7b38e9')}
rect(425,99,117,1,'#6523cb');rect(448,95,51,2,'#7d3ce9');
// Kitten, scarf blowing to the east
function outline(points,fill,b=1,c=ink){
 poly(points,fill);points.forEach(([x,y],i)=>line(x,y,...points[(i+1)%points.length],c,b))
}
outline([[482,86],[493,86],[497,82],[498,76],[501,73],[505,73],[508,76],[508,82],[505,88],[498,94],[481,94]],white,2)
poly([[485,90],[497,90],[505,84],[507,79],[506,85],[498,93],[485,93]],'#cdb2ff')
outline([[452,70],[449,78],[449,88],[446,90],[446,94],[456,94],[458,93],[460,94],[486,94],[489,91],[489,83],[485,76],[477,68]],white,2)
poly([[467,72],[478,71],[485,80],[488,90],[486,93],[463,93],[470,90],[474,83],[471,78]],'#d4beff')
line(457,86,457,93,ink,2);line(468,91,468,87,ink,2);line(468,87,472,85,ink,2);line(472,85,476,85,ink,2);
outline([[474,68],[485,66],[498,60],[506,62],[514,61],[510,66],[514,69],[502,71],[496,70],[483,76],[475,75]],blue,2);
line(488,68,498,63,'#ac87fe',2);line(498,63,507,64,'#ac87fe',2)
outline([[450,67],[452,76],[463,79],[476,77],[482,72],[479,66]],blue,2);
line(453,74,463,77,'#9562f8');line(463,77,477,74,'#9562f8');
outline([[443,53],[445,48],[447,34],[450,34],[459,42],[468,42],[481,33],[483,34],[484,50],[487,55],[487,62],[483,68],[475,72],[457,72],[447,69],[442,64],[442,55]],white,2)
poly([[448,49],[449,38],[456,44]],'#ffb6a8');poly([[472,44],[481,37],[481,49]],'#ffb6a8');
poly([[479,49],[483,48],[486,55],[486,63],[482,68],[474,71],[459,71],[453,69],[468,69],[477,65],[481,59]],'#d7c2ff');
rect(448,53,4,6,ink);rect(464,53,4,6,ink);rect(448,53,1,2,white);rect(464,53,1,2,white);
rect(445,61,5,2,'#ffafa4');rect(468,61,5,2,'#ffafa4');
rect(456,59,3,2,ink);rect(457,61,1,2,ink);rect(454,63,3,1,ink);rect(458,63,3,1,ink);rect(453,62,1,1,ink);rect(461,62,1,1,ink);
for(let a of [0,4]){line(437,58+a*1.5,443,59+a,ink);line(477,59+a,484,58+a*1.5,ink)}
star(436,52,'#ffac27',3);star(494,38,blue,2);star(501,31,white,3);
for(let x of [528,533,516,435]){
 let y=94;for(let n=0;n<8;n++){let dx=rand(12)-6,h=rand(10)+3;line(x,y,x+dx,y-h,ink,2);rect(x+dx-1,y-h,3,3,ink);rect(x+dx,y-h,1,2,'#9964f8')}
}
};
