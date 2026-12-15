from silk import *
import subprocess,shutil
if __name__=='__main__':
    data=read(sys.argv[1])
    convert(data,hide=False)
    subprocess.run(['./check'],check=True)
    data['hide']=detect(read('drc.json'))
    shutil.copy('drc.json',sys.argv[1][:-5]+'-pcb.json')
    print('Silkscreen suppressed on',len(data['hide']))
    Path(sys.argv[2]).write_text(json.dumps(data,indent=1))
    convert(data)
    subprocess.run(['./check'],check=True)
