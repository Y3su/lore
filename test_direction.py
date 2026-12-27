import urllib.request,json
from pathlib import Path
root=Path('auditions/direction')
def render(style,text,v='reffablecast'):
    path=root/('test-'+style+'.json')
    if path.exists():return
    body=dict(voice=v,text=text,mode='vox',acting=style,direction='')
    host='http://127.0.0.1:8764'
    req=urllib.request.Request(host+'/render',json.dumps(body).encode(),headers={'Content-Type':'application/json','Origin':host})
    with urllib.request.urlopen(req,timeout=360) as response:
        r=json.load(response)
    path.write_text(json.dumps({**body,**r},indent=2))
    print(r,flush=True)
render('shout','Get down! Get out of there, now!')
render('laugh','Oh, you really had me there!')
render('whisper',"Don't move. I think somebody's outside.",'af_heart')
