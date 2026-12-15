p='place.mjs'
s=open(p).read().replace("  return {...carrier,componentId:", """  if(i===0)pads.push(...parts.J20.pads.filter(p=>!p.drill).map(padMap))
  return {...carrier,componentId:""")
s=s.replace("if(o.gnd>=2)", "if(o.gnd===2||o.gnd===4)").replace("  }else weight(np.GND", """   if(o.gnd===4||o.gnd===5)weight(np.GND.filter(p=>p.ref==='J20'&&[1,14,15,28,29,42,43,56].includes(+p.number)&&p.drill||p.ref==='U3'))
  }else weight(np.GND""")
s=s.replace("if(ref==='U1')box[3]", """if(ref.startsWith('J'))box[3]=Math.max(-box[1],box[3])
 if(ref==='U1')box[3]""")
open(p,'w').write(s)
