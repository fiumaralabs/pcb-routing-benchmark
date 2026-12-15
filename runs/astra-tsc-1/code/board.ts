import fs from 'node:fs'
export const read = (p:string) => JSON.parse(fs.readFileSync(p,'utf8'))
export const write = (p:string,v:any) => fs.writeFileSync(p,JSON.stringify(v)+'\n')
export const design=read("design.json")
export const {components:parts,nets,rules,netclasses,classes}=design
export const layers=['top','inner1','inner2','inner3','inner4','bottom']
export const board={type:"pcb_board",pcb_board_id:"C1",width:33,height:31,num_layers:6,center:{x:0,y:0}, material:"fr4",thickness:1.6}
export const frame={maxX:board.width/2,minX:-board.width/2,maxY:board.height/2,minY:-board.height/2}
export const isRF=(n:string)=>netclasses[n]==='RF50'
export const pwr=(n:string)=>netclasses[n]==='Power'
export const short=(n:string)=>n.split('/').pop()
export const rnd=(x:number)=>Math.round(x*1e6)/1e6
export const rot=({x,y},r)=>[ {x,y}, {x:-y,y:x}, {x:-x,y:-y}, {x:y,y:-x} ][((r%360+360)%360)/90]
export const plus=(a,b)=>({x:rnd(a.x+b.x),y:rnd(a.y+b.y)})
export const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y)
export const box=(b,c,r)=>({...plus(c,rot(b,r)),w:r%180?b.h:b.w,h:r%180?b.w:b.h})
export function placedPads(pack){
  return pack.map(({componentId:ref,ccwRotationOffset:r,center,pads})=>{
    const f=parts[ref]
    const placed=f.pads.map(p=>{
      let a=plus(center,rot(p.off,r))
      const q=pads.find(q=>q.padId==p.id)
      if(q && dist(q.absoluteCenter,a)>2e-6)throw Error('offset '+p.id)
      return {...p,...a,bb:box(p.box,center,r),rotation:(r+p.theta)%360}
    })
    return {ref,center,rotation:r,court:f.court?box(f.court,center,r):undefined,pads:placed,
       keepouts:f.keepouts.map(poly=>poly.map(p=>plus(center,rot(p,r))))}
  })
}
export const cpads=Object.values(parts).flatMap(f=>f.pads).filter(p=>p.layers.length)
export const netByPin=Object.fromEntries(cpads.map(p=>[p.id.split('#')[0],p.net]))
