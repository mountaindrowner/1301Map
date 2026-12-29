"""How high each voice is (Hz, middle value) and how long each recording talks."""
import sys, subprocess, numpy as np
def ld(p):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).astype(float)
def f0(x,sr=16000):
    n=640; out=[]; top=np.sqrt((x**2).mean())
    for i in range(0,len(x)-2*n,320):
        w=x[i:i+2*n]; w=w-w.mean()
        if np.sqrt((w**2).mean())<top*.6: continue
        F=np.fft.rfft(w*np.hanning(2*n),4*n); a=np.fft.irfft(abs(F)**2); a/=a[0]+1e-12; lo,hi=sr//420,sr//75; k=lo+np.argmax(a[lo:hi])
        if a[k]>.45: out.append(sr/k)
    return np.median(out),np.percentile(out,10),np.percentile(out,90)
if __name__=="__main__":
    for p in sys.argv[1:]: print(p,"%.0f  (%.0f-%.0f)"%f0(ld(p)))
