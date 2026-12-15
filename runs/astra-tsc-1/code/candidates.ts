import {pack} from './pack'
import {read,write} from './board'
import {params,score,summary} from './variants'
for(const k of process.argv.slice(2).map(Number)){
 const o=read('cache/high.json').find(x=>x.i===k).o
 const out=pack(params(o))
 if(out.failed)throw Error(out.stopped)
 const q=score(out.pack)
 write('cache/h'+k+'.json',{...out,q,o})
 console.log(k,summary(q))
}
