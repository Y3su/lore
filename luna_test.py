from projected import D,mono16,direction,vox,json,np,sf,Path
base=mono16(Path('library/preset-af_heart.wav'))
ref=D/'luna-long.wav'
sf.write(ref,np.concatenate([base,np.zeros(4000),mono16('library/demo2.wav'),np.zeros(4000),mono16('library/demo5.wav')]),16000)
project=D/'luna-power.wav'
sf.write(project,np.concatenate([base,np.zeros(3200),mono16(D/'luna-laugh.wav')]),16000)
for case,source,style,text,seed in [
 ('power',project,direction,'WAIT!!! COME BACK!!! I NEED YOU HERE!!!',222),
 ('soft',ref,'Whisper in a soft low breathy voice, quiet but clear, keeping the same speaking tone','Wait! Come back! I need you here!',857),
 ('amused',ref,'Warm spontaneous chuckle followed by conversational speech with a smile','Ha ha! Wait! Come back! I need you here!',142)]:
    p=D/('luna-'+case+'-trial.wav')
    if not p.exists():
        r=vox.generate(p,text,style,source,seed)
        p.with_suffix('.json').write_text(json.dumps(dict(**r,seed=seed,direction=style,text=text,ref=source.name)))
        print(r,flush=True)
