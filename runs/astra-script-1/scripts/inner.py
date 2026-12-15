import routes as r
from collections import defaultdict
import math,sys
vs=defaultdict(list)
for n,l,w,p in r.traces:
 if l=='v':vs[n].append(p[0])
targets={}
def span(n,pad=0):
 u=vs[n]
 if pad:
  x,y=r.at('J20.'+str(pad))
  v=(max(.65,min(32.35,x)),max(.65,min(30.35,y)))
  if len(u)>1:targets[n+'_edge']=(u[-1],v)
  else:targets[n]=(u[0],v)
 if len(u)>1:targets[n]=(u[0],u[1])
for n in '''FLASH_SCK FLASH_CS FLASH_MISO FLASH_MOSI GNSS_HOST_TX GNSS_HOST_RX HOST_MODEM_TX HOST_MODEM_RX HOST_MODEM_CTS HOST_MODEM_RTS HOST_MODEM_NETWORK HOST_MODEM_STATUS MODEM_nRESET HOST_MODEM_POWERKEY HOST_MODEM_RESET SIM1_DET_N'''.split():
 if vs[n]:span(n)
for n,p in zip('CARRIER_SPI_MISO CARRIER_SPI_SCK GPIO0_AIN0 GPIO1_AIN1 CARRIER_SPI_MOSI GPIO5 CARRIER_I2C_SCL CARRIER_I2C_SDA'.split(),[22,23,24,25,26,12,31,30]):span(n,p)
if __name__=='__main__':
 for n,(s,t) in targets.items():print(n,*[round(x,4) for x in s+t],round(math.dist(s,t),2))
