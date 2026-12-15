import {pack} from './pack'
import {params,score} from './variants'
import {read,write} from './board'
const o=read('code/settings.json').placement
const out=pack(params(o))
if(out.failed)throw Error(out.stopped+' '+out.error)
const q=score(out.pack)
write(process.argv[2],{...out,q,o})
console.log('PackSolver2',out.pack.length,'components',out.iterations,'iterations')
