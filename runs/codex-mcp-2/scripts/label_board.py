from ops import call,frame
for text,x,y,size in [('SOM-C1',28,3.4,1.0),('REV C1',28,4.8,.7),('LTE',2.4,1.5,.65),('GNSS',10.5,29.0,.65),('2.4G',29.6,29.4,.65),('1',1.65,7.245,.65)]:
 print(call('add_board_text',{'text':text,'position':{'x':x,'y':y,'unit':'mm'},'layer':'F.SilkS','size':size,'thickness':.12}))
call('save_board',{});frame('place','Add module identity, antenna labels, and pin-one mark')
print(call('refill_zones',{}));call('save_board',{});frame('pour','Final filled board for release checks')
