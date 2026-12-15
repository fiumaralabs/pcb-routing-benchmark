// Portrait edit. Board preparation, copper, components and type adapted from contest-v4.js.
(()=>{
'use strict'
const c=document.querySelector('canvas').getContext('2d',{alpha:false,willReadFrequently:true})
const bg='#0d1117', panel='#141c26', white='#f1f5fa', grey='#b0bece', muted='#90a3b8',
 rule='#33404e', accent='#b39af8', cool='#84bde2', green='#91ccba', pad='#e5c992'
const cu=['#d77b6b','#568f8e','#9b9e67','#9183a8','#608e84','#598ec7']
const get=file=>fetch(file+'.json').then(r=>r.json())
const placed=.275,poured=.958,red='#f29388'
const speed=960, start=2.5
let d,runs,winner,limit,models,tools,tsc
window.FPS=60
window.ready=(async()=>{
  d=await get('data-final')
  runs=d.runs
  limit=Math.max(...runs.map(r=>r.seconds))
  winner=runs.find(r=>r.key===d.winner)
  models=d.models.map(m=>{
    const [name,effort]=m.label.replace('Claude ','').split(' · ')
    return name.startsWith('Opus')?name+' '+effort.split(' ')[1].slice(0,3):name
  })
  tools=d.tools.map(t=>t.label.replace('KiCad ',''))
  tsc=runs.filter(r=>r.tool===tools[2])
  await Promise.all(runs.map(async r=>{
    r.g=prepareBoard(await get('geometry-final/'+r.key),r.seconds/speed)
  }))
  return 30
})()

function group(a,draw){
  if(a<=0)return
  c.save()
  c.globalAlpha*=sat(a)
  draw()
  c.restore()
}
function box(x,y,w,h,color){c.fillStyle=color;c.fillRect(x,y,w,h)}
function hline(y,x=60,end=1860,col=rule){box(x,Math.round(y),end-x,1,col)}
function vline(x,y,end,col=rule){box(Math.round(x),y,1,end-y,col)}
function type(s,x,y,size,color=white,weight=400,align='left',spacing=-.004){
  c.font=weight+' '+size+'px system-ui, sans-serif'
  c.letterSpacing=spacing*size+'px'
  c.textAlign=align
  c.textBaseline='middle'
  c.fillStyle=color
  // Keep digits in mixed labels on the same advance as the animated figures.
  if(s.length>1&&/\d/.test(s)){
    const pieces=s.match(/\d|\D+/g)
    const widths=pieces.map(part=>/\d/.test(part)?size*.618:c.measureText(part).width)
    x-=widths.reduce((sum,w)=>sum+w,0)*(align==='center'?.5:align==='right'?1:0)
    pieces.forEach((part,i)=>{
      const digit=/\d/.test(part)
      c.textAlign=digit?'center':'left'
      c.fillText(part,x+(digit?widths[i]/2:0),y)
      x+=widths[i]
    })
    return
  }
  c.fillText(s,x,y)
}
function cap(s,x,y,size=22,color=grey,align='left'){
  type(s.toUpperCase(),x,y,size,color,400,align,.083)
}
// Fixed digit slots keep the columns aligned even with proportional system figures.
function number(s,x,y,size,color=white,weight=600){
  for(const digit of [...String(s)].reverse()){
    const step=size*(digit==='.'?.265:.618)
    type(digit,x-step/2,y,size,color,weight,'center',0)
    x-=step
  }
}
function prepareBoard(g,seconds){
  g.anchor=g.footprints.find(f=>f.ref==='J20')
  ;[g.x,g.y]=g.anchor.end
  g.rim=path(g.outline)
  g.zones.forEach(z=>z.path=path(z.polys))
  g.parts=g.footprints.filter(f=>f!==g.anchor)
  for(const f of g.footprints){
    pads(f)
  }
  // Compact the input's parking grid. Fit each courtyard to its own cell.
  const sorted=g.parts.slice().sort((a,b)=>a.start[1]-b.start[1])
  for(let row=0;sorted.length;row++){
    const items=sorted.splice(0,row?9:8).sort((a,b)=>a.start[0]-b.start[0])
    items.forEach((f,i)=>{
      const [x,y,a]=f.end,turn=((f.start[2]-a+540)%360-180)*rad
      const points=f.body.flat().map(([u,v])=>[(u-x)*cos(turn)-(v-y)*sin(turn),(v-y)*cos(turn)+(u-x)*sin(turn)])
      const bounds=k=>[Math.min(...points.map(p=>p[k])),Math.max(...points.map(p=>p[k]))]
      const [l,r]=bounds(0),[top,bottom]=bounds(1)
      const dx=row?3:3.39,dy=row?2.68:4.15
      f.mag=Math.min(1.13,(dx-.45)/(r-l),(dy-.37)/(bottom-top))
      f.u=(i-(row?4:3.5))*dx-(l+r)*f.mag/2
      f.v=(row?-7.85+(row-1)*dy:-11.31)-(top+bottom)*f.mag/2
    })
  }
  g.length=0
  for(const t of g.tracks){
    t.offset=g.length
    g.length+=t.length
  }
  g.viaFade=seconds?.1/seconds:0
  for(const [i,v] of g.vias.entries()){
    let best=.001,at=g.length*(i+.5)/g.vias.length
    for(const t of g.tracks){
      if(t.net!==v.net)continue
      for(const end of [t.start,t.end]){
        let dist=Math.hypot(end[0]-v.pos[0],end[1]-v.pos[1])
        if(dist<best){best=dist;at=t.offset+(end===t.end?t.length:0)}
      }
    }
    v.order=at/g.length
  }
  // Keep the order of connected endpoints, staggering grouped stitching vias.
  g.vias.sort((a,b)=>a.order-b.order).forEach((v,i)=>{
    v.at=placed+(poured-placed)*lerp(v.order,(i+.5)/g.vias.length,.64)
  })
  g.images={}
  return g
}
function component(b,f,tiny,l=-1){
  if(f.ref!=='J20'){
    b.fillStyle='#19243248';b.fill(f.shell)
    b.strokeStyle=tiny?'#8191a4ae':'#9dafbeaa'
    b.lineWidth=tiny?.078:.037
    b.stroke(f.shell)
  }
  b.fillStyle=pad;b.fill(f.metal)
  if(l<0||l===5){b.fillStyle='#a5afbe88';b.fill(f.bottom)}
  b.fillStyle=bg;b.fill(f.holes)
}
function parts(b,g,p,tiny){
  g.parts.forEach((f,i)=>{
    const u=1-phased(.86*i/(g.parts.length-1),.86*i/(g.parts.length-1)+.14,p/placed)
    if(u<=0){component(b,f,tiny);return}
    const [x,y,a]=f.end,scale=lerp(1,f.mag,u)
    b.save()
    b.translate(lerp(x,g.x+f.u,u),lerp(y,g.y+f.v,u))
    b.rotate(u*((f.start[2]-a+540)%360-180)*rad)
    b.scale(scale,scale);b.translate(-x,-y)
    component(b,f,tiny)
    b.restore()
  })
}
function viaMark(b,v,tiny,s){
  const [x,y]=v.pos
  circ(b,x,y,Math.max(v.size,tiny?.39:.30)/2*s,'#d7dce0')
  circ(b,x,y,v.drill/2*s,bg)
}
function copperArt(b,g,p,tiny,l=-1){
  const exploded=l>=0
  if(p>poured||exploded){
    b.save()
    b.globalAlpha*=exploded?1:phased(poured,1,p)
    for(const z of g.zones)if(!exploded||z.layer===l){
      b.fillStyle=cu[z.layer]+(exploded?'98':z.layer===0?'2f':z.layer===5?'19':'0a')
      b.fill(z.path,'evenodd')
    }
    b.restore()
  }
  const length=g.length*sat((p-placed)/(poured-placed))
  for(const t of g.tracks){
    if(t.offset>=length)break
    if(exploded&&t.layer!==l)continue
    const u=sat((length-t.offset)/t.length),[x,y]=t.start,[xx,yy]=t.end
    line(b,x,y,lerp(x,xx,u),lerp(y,yy,u),cu[t.layer]+(t.layer===0||t.layer===5||exploded?'ff':'ac'),Math.max(t.width,tiny?.17:.1))
  }
  for(const v of g.vias)if(p>v.at){
    const u=ease(sat((p-v.at)/g.viaFade))
    b.save();b.globalAlpha*=u;viaMark(b,v,tiny,.6+.4*u);b.restore()
  }
}
function boardArt(b,g,p,tiny,l=-1,empty=false){
  b.save();b.translate(-g.x,-g.y)
  b.lineCap='round';b.lineJoin='round'
  b.fillStyle=panel;b.fill(g.rim)
  b.strokeStyle=l<0?'#bec9d5':cu[l];b.lineWidth=tiny?.137:.066;b.stroke(g.rim)
  if(p>placed)copperArt(b,g,p,tiny,l)
  if(l<=0&&!empty)parts(b,g,p,tiny)
  component(b,g.anchor,tiny,l)
  b.restore()
}
function boardImage(g,p,tiny=true,l=-1,empty=false){
  const id=[tiny,l,empty,Math.floor(p)].join('/')
  if(g.images[id]&&(p===0||p>=1))return g.images[id]
  const scale=tiny?10:35,ctx=p>0&&p<1?g.buffer??=surface(36*scale):surface(36*scale)
  ctx.reset()
  ctx.scale(scale,scale);ctx.translate(18,18)
  boardArt(ctx,g,p,tiny,l,empty)
  if(p===0||p>=1)g.images[id]=ctx.canvas
  return ctx.canvas
}
function paint(g,x,y,w,p,empty=false){
  group(1,()=>{
    c.translate(x,y);c.scale(w/33,w/33)
    const tiny=w<300
    c.imageSmoothingQuality='medium'
    c.drawImage(boardImage(g,p,tiny,-1,empty),-18,-18,36,36)
  })
}
const mid=(s,y,size,color=white,weight=600)=>type(s,540,y,size,color,weight,'center',-.021)
const ruleAt=y=>hline(y,62,1018)
const mins=m=>Math.round(m.minutes)+' min'
const columns=6, firstX=329, firstY=393, rowPitch=177, pitch=124, tile=108
function state(t){
  const seconds=Math.min(limit,Math.max(0,Math.round((t-start)*speed*1e6)/1e6))
  const m=Math.floor(seconds/60)
  const finished=runs.filter(r=>r.seconds<=seconds)
  const passed=finished.filter(r=>r.done).length
  return {seconds,clock:Math.floor(m/60)+':'+String(m%60).padStart(2,'0'),speed,
    progress:runs.map(r=>sat(seconds/r.seconds)),passed,failed:finished.length-passed}
}
window.audit=t=>({models,tools,...state(t)})
function tick(x,y,pass,size=1){
  group(1,()=>{
    c.translate(x,y);c.scale(size,size)
    c.lineCap=c.lineJoin='round'
    c.beginPath()
    if(pass){c.moveTo(-10,0);c.lineTo(-3,7);c.lineTo(11,-8)}
    else{c.moveTo(-8,-8);c.lineTo(8,8);c.moveTo(-8,8);c.lineTo(8,-8)}
    c.strokeStyle=pass?green:red;c.lineWidth=4.5;c.stroke()
  })
}
function hero(t){
  const k=S(2,start,t)
  group(1-S(2,2.18,t),()=>{
    mid(d.models.length+' AIs designed',143,102)
    mid('the same PCB',246,102,accent)
    mid(runs.length+' boards · blind-judged',330,41,grey,500)
  })
  const x=lerp(540,firstX,k),y=lerp(812,firstY,k)
  group(1-S(2.41,start,t),()=>paint(winner.g,x,y,lerp(832+24*Math.min(2,t),tile,k),1))
}
function timeHeader({seconds,clock,passed,failed}){
  type(clock,61,154,119,white,650)
  type('h',337,174,55,grey,500)
  c.beginPath();c.roundRect(409,132,203,54,27);c.fillStyle='#1b2c3c';c.fill()
  type('×'+speed+' speed',510,158,29,cool,550,'center')
  ;[[passed,green,'passed'],[failed,red,'failed']].forEach(([count,color,label],i)=>{
    const x=763+i*177
    number(count,x+String(count).length*58*.309,139,58,color)
    type(label,x,195,30,grey,500,'center')
  })
  box(62,238,956,4,rule)
  box(62,238,956*seconds/limit,4,cool)
}
function grid(t){
  const frame=state(t)
  timeHeader(frame)
  const light=S(13.43,14.18,t)
  group(light,()=>{
    box(62,324,956,rowPitch,'#1c1c2d')
    c.strokeStyle='#a48cdd';c.lineWidth=3
    c.strokeRect(62,324,956,rowPitch)
    box(62,325,5,rowPitch-2,accent)
  })
  for(let i=0;i<3;i++){
    const x=firstX+pitch*(2*i+.5)
    type(tools[i],x,282,36,white,600,'center')
    if(i>0)vline(x-pitch,265,1209,rule)
  }
  for(let i=0;i<5;i++){
    const y=firstY+rowPitch*i
    const name=models[i],split=name.lastIndexOf(' ')
    type(name.slice(0,split),77,y+1,36,white,600)
    type(name.slice(split+1),77,y+43,36,white,550)
    if(i>0)ruleAt(y-69)
    if(i===0)group(light,()=>{
      type(name.slice(0,split),77,y+1,36,accent,600)
      type(name.slice(split+1),77,y+43,36,accent,550)
    })
  }
  d.tiles.forEach((key,i)=>{
    const x=firstX+pitch*(i%columns),y=firstY+rowPitch*Math.floor(i/columns)
    if(!key){
      type('not run',x,y+18,26,muted,450,'center')
      return
    }
    const r=runs[i],p=frame.progress[i],color=p===1?(r.done?green:red):cool
    group(i?1:S(2.4,start,t),()=>paint(r.g,x,y,tile,p))
    box(x-tile/2,y+65,tile,5,rule)
    box(x-tile/2,y+65,tile*p,5,color)
    if(p===1){
      tick(x-40,y+88,r.done,.91)
      type(mins(r),x+14,y+88,22,color,550,'center')
    }
  })
  mid('Reconstructed from final layouts',1238,28,muted,450)
}
function finding(t){
  const i=Math.floor(((t-15)*60+1e-6)/200),u=t-15-i*10/3
  const enter=S(0,.42,u)
  const inMotion=s=>S(s,s+.65,u)
  group(1,()=>{
    c.translate(0,17*(1-enter))
    if(i===0){
      mid(models[0],185,104)
      mid('ranked #'+winner.rank,343,148,accent,680)
      mid('with both blind judges',491,79)
    }else if(i===1){
      mid(tools[2]+':',185,104)
      mid(d.tools[2].done+' of '+tsc.length,343,159,green,680)
      mid('boards passed',491,86)
    }else{
      mid(models[1]+':',185,104)
      mid(mins(d.models[1]),343,153,pad,680)
      mid('a run',491,86)
    }
  })
  ruleAt(583)
  if(i===0){
    tools.forEach((tool,j)=>type(tool,220+j*320,648,36,grey,550,'center'))
    runs.slice(0,6).forEach((r,j)=>{
      const x=220+320*Math.floor(j/2),y=787+262*(j%2)
      const w=168+10*inMotion(.07*j)+4*u
      paint(r.g,x,y,w,1)
      if(!j){
        c.lineWidth=3;c.strokeStyle=accent
        c.strokeRect(x-w/2-13,y-w*.47-11,w+26,w*.94+22)
      }
      type(Object.values(r.ranks).map(v=>'#'+v).join('  /  '),x,y+133,33,j?white:accent,600,'center')
    })
    mid(d.judges.join(' / ')+' ranks',1233,29,grey,450)
  }else if(i===1){
    tsc.forEach((r,j)=>{
      const x=183+238*Math.floor(j/2),y=789+290*(j%2)
      if(j%2===0)type(models[Math.floor(j/2)],x,645,29,white,550,'center')
      const w=181+5*u
      paint(r.g,x,y,w,1)
      const reveal=inMotion(.1*j)
      box(x-w/2,y+127,w,7,rule)
      box(x-w/2,y+127,w*reveal,7,r.done?green:red)
      box(x-36,y+101,72,59,bg)
      group(reveal,()=>tick(x,y+130,r.done,1.92))
    })
  }else{
    mid('Average across Scripts and MCP',674,40,grey,500)
    ;[1,0].forEach((j,index)=>{
      const m=d.models[j],y=842+index*250,color=j?pad:accent
      paint(runs[6*j].g,163,y,161+5*u,1)
      type(models[j],303,y-38,51,white,600)
      type(mins(m),1008,y-38,50,color,600,'right')
      box(304,y+24,704,43,'#233040')
      box(304,y+24,704*(m.minutes/d.models[1].minutes)*S(.06,1.12,u),43,color)
    })
  }
}
function layers(t){
  const tilt=S(25,26.15,t)*(1-S(27.29,28.6,t))
  const spread=S(25.28,26.55,t)*(1-S(27.16,28.42,t))
  const end=S(27.72,28.74,t)
  const y=lerp(667,465,end)
  const w=lerp(lerp(827,655,tilt),660-15*(t-28.7),end)
  const angle=-.5*tilt-.09*S(25,28.4,t)*(1-end),sy=1-.68*tilt
  const separate=S(.03,.46,tilt)
  const gap=129*spread
  function project(index,img){
    group(1,()=>{
      c.translate(540,y+(index-2.5)*gap)
      c.scale(w/33,sy*w/33);c.rotate(angle)
      c.imageSmoothingQuality='high'
      c.drawImage(img,-18,-18,36,36)
    })
  }
  group(1-S(27.52,27.98,t),()=>{
    mid(models[0],137,65)
    const calls=[winner.vias+' vias',Math.round(winner.mm)+' mm track',mins(winner)]
    calls.forEach((s,j)=>type(s,[194,548,902][j],1202,47,[white,pad,cool][j],600,'center'))
  })
  if(separate<1)project(2.5,boardImage(winner.g,1,false))
  group(separate,()=>{
    for(let i=d.layers.length-1;i>=0;i--)project(i,boardImage(winner.g,1,false,i))
  })
  group(S(28.36,28.68,t),()=>{
    mid('Not built yet.',923,103)
    mid('Fab is next.',1036,103,accent)
    mid('one design · '+winnerPair()+' runs per setup',1195,40,grey,500)
  })
}
function winnerPair(){return runs.filter(r=>r.model===winner.model&&r.tool===winner.tool).length}
window.render=t=>{
  box(0,0,1080,1350,bg)
  if(t>2&&t<15)group(S(2.19,2.49,t),()=>grid(t))
  if(t<start)hero(t)
  if(t>=15&&t<25)finding(t)
  if(t>=25)layers(t)
}
})()
