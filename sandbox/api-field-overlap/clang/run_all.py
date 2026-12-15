import sys, re, os, subprocess, concurrent.futures as cf, time
cfg, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
proj = open(os.path.join(cfg, 'AddOn.vcxproj'), encoding='utf-8').read()
files = [f for f in re.findall(r'<ClCompile Include="([^"]+)"', proj) if f.replace('\\', '/').find('/Sources/') >= 0 and f.endswith('.cpp')]
files = sorted(set(files))
here = os.path.dirname(os.path.abspath(__file__))
def job(f):
    out = os.path.join(outdir, os.path.basename(f) + '.json')
    t = time.time()
    r = subprocess.run([sys.executable, os.path.join(here, 'tu_worker.py'), cfg, f, out], capture_output=True, text=True)
    return os.path.basename(f), round(time.time() - t, 1), r.returncode, r.stderr[-300:]
print(len(files), 'files', flush=True)
with cf.ThreadPoolExecutor(6) as ex:
    for name, sec, rc, err in ex.map(job, files):
        print(name, sec, 'rc', rc, err.strip().replace('\n', ' ')[:200], flush=True)
