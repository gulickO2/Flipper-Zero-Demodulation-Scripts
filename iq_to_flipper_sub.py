#!/usr/bin/env python3
import sys,os,math
import numpy as np
from math import ceil
def load_complex16s(path):
    d=np.fromfile(path,dtype=np.int16)
    if d.size<4:raise RuntimeError("IQ file too small")
    if d.size%2!=0: d=d[:-1]
    i=d[0::2].astype(np.float32); q=d[1::2].astype(np.float32)
    return i+1j*q
def smooth_signal(x,win):
    if win<=1: return x
    w=np.ones(win,dtype=np.float32)/float(win)
    return np.convolve(x,w,mode='same')
def otsu_threshold(arr,nbins=256):
    a=arr.ravel()
    h,e=np.histogram(a,bins=nbins)
    centers=(e[:-1]+e[1:])/2.0
    total=a.size; sum_all=(h*centers).sum()
    weight_bg=0.0; sum_bg=0.0; max_var=-1.0; thresh=centers[0]
    for i in range(nbins):
        weight_bg+=h[i]
        if weight_bg==0: continue
        weight_fg=total-weight_bg
        if weight_fg==0: break
        sum_bg+=h[i]*centers[i]
        mean_bg=sum_bg/weight_bg
        mean_fg=(sum_all-sum_bg)/weight_fg
        var_between=weight_bg*weight_fg*(mean_bg-mean_fg)**2
        if var_between>max_var:
            max_var=var_between; thresh=centers[i]
    return float(thresh)
def runs_from_binary(binarr):
    if len(binarr)==0: return [],0
    diff=np.diff(binarr.astype(np.int8))
    idx=np.where(diff!=0)[0]+1
    b=np.concatenate(([0],idx,[len(binarr)]))
    runs=np.diff(b)
    start_level=int(binarr[0])
    return runs.tolist(),start_level
def compress_same_sign(signed):
    out=[]
    for v in signed:
        if v==0: continue
        if not out: out.append(int(v))
        else:
            if (out[-1]>0 and v>0) or (out[-1]<0 and v<0): out[-1]=int(out[-1]+v)
            else: out.append(int(v))
    return out
def write_flipper_sub(path,freq_hz,signed_list,max_per_line=512):
    with open(path,"w",newline="\n") as f:
        f.write("Filetype: Flipper SubGhz RAW File\n")
        f.write("Version: 1\n")
        f.write(f"Frequency: {int(freq_hz)}\n")
        f.write("Preset: FuriHalSubGhzPresetOok650Async\n")
        f.write("Protocol: RAW\n")
        n=len(signed_list)
        for i in range(0,n,max_per_line):
            chunk=signed_list[i:i+max_per_line]
            f.write("RAW_Data: "+" ".join(str(int(x)) for x in chunk)+"\n")
def main():
    if len(sys.argv)<2:
        print("Usage: python3 iq_to_flipper_sub.py /path/to/file.complex16s"); sys.exit(1)
    iq_path=sys.argv[1]
    SAMPLE_RATE=1_000_000; FREQ_HZ=315_000_000; SMOOTH_US=20; MIN_GLITCH_SAMPLES=2; PAUSE_DETECT_US=20000; REPEATS=4; OUTPUT_SUB="hardcoded_output.sub"; DURATIONS_TXT="extracted_durations_hardpause.txt"
    if not os.path.exists(iq_path): raise SystemExit("IQ file not found: "+iq_path)
    iq=load_complex16s(iq_path)
    print("Loaded samples:",iq.size)
    power=(iq.real.astype(np.float32)**2+iq.imag.astype(np.float32)**2)
    win_samples=max(1,int(round(SMOOTH_US*(SAMPLE_RATE/1e6))))
    env=smooth_signal(power,win_samples)
    env=env-env.min()
    if env.max()>0: env=env/env.max()
    th=otsu_threshold(env)
    print(f"Otsu threshold (normalized): {th:.4f}")
    binary=(env>=th).astype(np.int8)
    runs,start_level=runs_from_binary(binary)
    if len(runs)>1 and MIN_GLITCH_SAMPLES>0:
        merged=[]; lvl=start_level
        for r in runs:
            if r<=MIN_GLITCH_SAMPLES and merged: merged[-1]+=r
            else: merged.append(r)
            lvl=1-lvl
        runs=merged
        rebuilt=np.empty(sum(runs),dtype=np.int8)
        pos=0; lvl=start_level
        for r in runs:
            rebuilt[pos:pos+r]=lvl; pos+=r; lvl=1-lvl
        binary=rebuilt
        runs,start_level=runs_from_binary(binary)
    durations_us=[int(round(r*(1_000_000.0/SAMPLE_RATE))) for r in runs]
    signed_runs=[]; lvl=start_level
    for d in durations_us:
        signed_runs.append(int(d if lvl==1 else -d)); lvl=1-lvl
    compressed=compress_same_sign(signed_runs)
    if compressed and compressed[0]<0:
        compressed=[-x for x in compressed]
    frames=[]; cur=[]
    for v in compressed:
        if v<0 and abs(v)>=PAUSE_DETECT_US:
            if cur: frames.append(cur); cur=[]
            cur=[]
        else:
            cur.append(v)
    if cur: frames.append(cur)
    if not frames: raise SystemExit("No frames detected")
    print("Detected frames:",len(frames))
    for i,f in enumerate(frames): print(f"Frame {i+1} length (pulses): {len(f)}")
    final=[]
    for rpt in range(REPEATS):
        for fi,frame in enumerate(frames):
            final.extend(frame)
            if rpt!=REPEATS-1 or fi!=len(frames)-1:
                # find original trailing pause for this frame in compressed sequence
                pass
    # preserve original pauses: scan compressed to extract frame+pause groups in order
    groups=[]; grp=[]; iterator=iter(compressed)
    for v in compressed:
        if v<0 and abs(v)>=PAUSE_DETECT_US:
            if grp:
                grp.append(v)
                groups.append(grp)
                grp=[]
            else:
                groups.append([v])
        else:
            if not grp: grp=[]
            grp.append(v)
    if grp: groups.append(grp)
    if not groups:
        # fallback: treat frames (without pauses) as frames with no trailing pause
        groups=[f[:] for f in frames]
    # repeat groups in final with original pauses preserved
    final=[]
    for r in range(REPEATS):
        for gi,g in enumerate(groups):
            final.extend(g)
    final_compressed=compress_same_sign(final)
    if final_compressed and final_compressed[0]<0:
        final_compressed=[-x for x in final_compressed]
    write_flipper_sub(OUTPUT_SUB,FREQ_HZ,final_compressed)
    with open(DURATIONS_TXT,"w") as fh:
        fh.write("\n".join(str(int(x)) for x in final_compressed))
    print("Wrote .sub:",OUTPUT_SUB)
    print("Wrote durations:",DURATIONS_TXT)
    print("Final entries:",len(final_compressed))
    print("Total microseconds (sum abs):",sum(abs(x) for x in final_compressed))
    preview=final_compressed[:20]
    print("Preview first 20 durations:",preview)
if __name__=="__main__":
    main()
