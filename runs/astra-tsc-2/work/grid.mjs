import {Circuit} from '@tscircuit/core'
import React from 'react'
import {parts} from './board.mjs'
import fs from 'node:fs'
const h=React.createElement
function grid(ids,cols,gap){
 const circuit=new Circuit()
 const f=parts[ids[0]], xspan=Math.max(...f.pads.map(p=>p.x+p.sx/2))-Math.min(...f.pads.map(p=>p.x-p.sx/2)),yspan=Math.max(...f.pads.map(p=>p.y+p.sy/2))-Math.min(...f.pads.map(p=>p.y-p.sy/2))
 const group=h('group',{pcbGrid:true,pcbGridCols:cols,pcbGridColumnGap:f.court[2]-f.court[0]-xspan+gap,pcbGridRowGap:f.court[3]-f.court[1]-yspan+gap},...ids.map(id=>h('chip',{name:id,pinLabels:Object.fromEntries(parts[id].pads.map(p=>['pin'+p.number,['P'+p.number]])),footprint:h('footprint',{},...parts[id].pads.map(p=>h('smtpad',{shape:'rect',width:p.sx,height:p.sy,pcbX:p.x,pcbY:p.y,portHints:['pin'+p.number],rectBorderRadius:p.radius}))) })))
 circuit.add(h('board',{width:33,height:31,layers:6,routingDisabled:true,schLayout:{layoutMode:'none'}},group))
 circuit.render()
 let all=circuit.getCircuitJson(),pcs=all.filter(p=>p.type==='pcb_component')
 let err=all.filter(p=>p.type.includes('error'))
 if(err.length)throw Error(err[0].message?.slice(0,200))
 return pcs.map(c=>({componentId:all.find(p=>p.source_component_id===c.source_component_id&&p.type==='source_component').name,center:c.center,ccwRotationOffset:c.rotation}))
}
let grids={}
for(const ids of [['L4','L5','L6'],['L4','L5','L6','C40','C41','C42'],['R68','R69','R70','R71'],['C4','C5','C6','C7']]){
 const row=grid(ids,ids[0]==='L4'?3:1,.04)
 console.log(row)
 grids[ids.join(',')]=row
}
fs.writeFileSync('grid.json',JSON.stringify(grids,null,2))
