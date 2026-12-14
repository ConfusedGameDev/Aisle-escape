// "Night Shift FM" — original 32-bar breakbeat score. No samples.
// node tools/score.mjs | ffmpeg -f f32le -ar 44100 -ac 2 -i - -b:a 192k assets/night-shift.mp3
const rate=44100, step=60/172/4, bars=32, frames=Math.round(rate*step*16*bars);
const L=new Float32Array(frames),R=new Float32Array(frames);
const {sin,cos,exp,tanh,PI}=Math, tau=PI*2, hz=n=>440*2**((n-69)/12);
let seed=713;
function noise(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/2147483648-1}
function hit(at,d,level,pan,voice){
  const start=Math.round(at*step*rate),count=Math.floor(rate*d);
  for(let i=0;i<count;i++){
    const k=(start+i+frames)%frames;
    const x=level*voice(i/rate)*Math.min(1,i/12,(count-i)/180);
    L[k]+=x*(1-pan);R[k]+=x*(1+pan);
  }
}
function kick(at,vol=1){
  hit(at,.31,vol,0,t=>tanh(1.85*sin(tau*(51*t+2.3*(1-exp(-t*57)))))*exp(-t*16)+noise()*.39*exp(-t*340));
}
function snare(at,vol=1){
  let low=0,mid=0;
  hit(at,.24,vol,-.04,t=>{
    const n=noise();low+=(n-low)*.16;mid+=(n-mid)*.76;
    const shell=sin(tau*(179*t+.42*(1-exp(-t*72))))+.41*sin(tau*332*t);
    const snap=(mid-low)*(.74+.38*cos(t*342))*exp(-t*16);
    return tanh(shell*.88*exp(-t*39)+snap*1.9+(n-mid)*.73*exp(-t*38));
  });
  hit(at+.18,.13,.23*vol,.32,t=>noise()*exp(-t*33));
}
function hat(at,open,vol,pan){
  let prev=0;
  hit(at,open?.24:.082,vol,pan,t=>{
    const n=noise(),h=n-prev;prev=n;
    return (h*.57+.17*sin(t*50237+sin(t*16129)*3))*exp(-t*(open?16:69));
  });
}
function bass(at,n,d,slide=0){
  const f=hz(n);
  let p=0,a=0,b=0;
  hit(at,d*step,.62,0,t=>{
    const bend=slide* Math.max(0,1-t/.079);
    p+=f*2**(bend/12)/rate;
    const saw=x=>2*(x-Math.floor(x)) - 1;
    const raw=saw(p*1.991)+saw(p*2.009+.23)+.32*saw(p*4.02);
    const cut=.024+.089*exp(-t*10)+.016*sin(t*32);
    a+=cut*(raw-a);b+=cut*(a-b);
    const duck=Math.min(1,.2+t*15),env=Math.min(1,t*190,(d*step-t)*63);
    return env*duck*(.80*sin(tau*p)+.51*tanh(2.25*b)+.12*sin(tau*p*2));
  });
}
function stab(at,notes,gain,d){
  for(const [j,n] of notes.entries()){
    const f=hz(n);
    for(const side of [-1,1]){
      hit(at+.024*j,d,gain,side*.38,t=>{
        const p=tau*f*t*(1+.004*side-.04*exp(-t*88));
        return Math.min(1,t*108)*exp(-t*3.25/d)*tanh(1.6*sin(p)+.77*sin(2*p)+.51*sin(3*p)+.22*sin(5*p));
      });
    }
  }
}
function chirp(at,n,d,gain){
  const f=hz(n);
  for(const [lag,g,pan] of [[0,1,.12],[3,.27,-.58],[6,.13,.65]]){
    hit(at+lag,d*step,gain*g,pan,t=>{
      const v=t/(d*step),p=tau*f*t+.15*sin(34*t)-1.45*exp(-t*90);
      const vowel=sin(p+1.14*sin(2*p)+.48*sin(4*p))+sin(3*p+.75*sin(p))*.45;
      return tanh(vowel)*Math.min(1,t*143,(1-v)*8)*(1-.37*v);
    });
  }
}
function scratch(at,d){
  let z=0;
  hit(at,d*step,.23,-.21,t=>{
    const v=t/(d*step),p=49*sin(PI*v)+11*sin(tau*v);
    z+=.29*(noise()-z);
    return sin(PI*v)*(.6*sin(p+2*sin(p*3))+.26*sin(6*p)+z)*(.63+.37*cos(v*21));
  });
}
const chords=[[49,52,56,59,63],[45,52,56,59,61],[42,49,52,56,57],[44,51,54,59,63]];
const riffs=[
  [[0,0,2.65],[3,12,.8],[6,0,3.5],[10,7,1.7],[13,10,2.7]],
  [[0,0,4],[5,7,.8],[7,12,2.5],[10,0,2.6],[14,3,1.6]],
  [[0,0,2.8],[3,12,2.7],[7,0,1.7],[10,7,3.7],[14,12,1]],
  [[0,0,4.7],[6,12,1.3],[8,7,2],[11,0,1.7],[13,7,1.4],[15,12,.85]]
];
const calls=[[[2,73,1.4],[5,76,1],[7,78,2.8],[11,76,.85],[14,73,1.6]],
  [[1,71,1],[3,68,2.8],[10,66,1.25],[12,68,3]],
  [[2,73,1],[4,76,1],[6,78,1.7],[9,80,2.6],[13,83,1]],
  [[0,80,2],[3,78,1.5],[6,76,2],[10,71,1],[11,73,2]]];
for(let bar=0;bar<bars;bar++){
  const base=16*bar, phrase=bar%8, c=Math.floor(phrase/2);
  const drop=bar>=16&&bar<20,fill=phrase===7;
  const root=[37,33,30,32][c];
  const kicks=[[0,10],[0,7,10],[0,3,10],[0,6,10,15]][bar%4];
  for(let s=0;s<16;s++){
    const at=base+s+(s%2?.048:0);
    if(fill&&s>=12){
      snare(at,.58+(s%2)*.22);
      if(s===15)snare(at+.46,.55);
      continue;
    }
    if(kicks.includes(s)&&(!drop||s===0))kick(at,s===0||s===10?1:.72);
    if(drop?s===8:(s===4||s===12))snare(at,.95);
    if(!drop&&[6,9,15].includes(s))snare(at+.045,s===9?.18:.28);
    if(!drop||s%2===0)hat(at,s%8===2,s%2?.107:s%4?.245:.174,s%4?-.24:.35);
    if(s%4===3&&!drop)hit(at,.085,.105,.46,t=>sin(1260*t+6*sin(129*t))*exp(-43*t));
  }
  if(phrase===0)hit(base,1.4,.27,.23,t=>noise()*exp(-4*t));
  if(!drop){
    for(const [s,interval,d] of riffs[(bar+Math.floor(bar/8))%4]){
      if(!fill||s<12)bass(base+s,root+interval,d,s===0?7:0);
    }
  }else bass(base,root,7,12);
  for(const s of drop?[0,7]:bar%2?[2,6,11]:[2,7,14]){
    if(!fill||s<12)stab(base+s,chords[c],drop?.066:.083,drop?.92:.21);
  }
  if((bar>=4&&bar<8)||(bar>=12&&bar<16)||bar>=20){
    for(const [s,n,d] of calls[bar%4])chirp(base+s,n+(bar>=24&&bar<28?-12:0),d,.225);
  }else if(phrase%2) {
    scratch(base+8,2.5);scratch(base+11,1.4);
  }
  if(fill||bar===19){
    scratch(base+12,3.95);
    hit(base+8,8*step,.14,.2,t=>noise()*(t/(8*step))**3);
  }
}
// Soft saturation and a short stereo room return. Wrap all tails across the loop.
const pcm=new Float32Array(frames*2);
for(let i=0;i<frames;i++){
  const j=(i+frames-1617)%frames,k=(i+frames-2283)%frames;
  pcm[2*i]=.46*tanh(1.19*(L[i]+R[j]*.069));
  pcm[2*i+1]=.46*tanh(1.19*(R[i]+L[k]*.069));
}
process.stdout.write(Buffer.from(pcm.buffer));
