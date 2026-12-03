"""Polite crawl of pubwiki's 1927 directory pages. Usage: crawl1927.py CACHE_DIR"""
import re, subprocess, sys, time, os
cache = sys.argv[1]
base = "https://pubwiki.co.uk/LondonPubs1927/"
todo, done = ["index.shtml"], []
pat = re.compile(r'href\s*=\s*["\']?((?:/LondonPubs1927/)?London1927[A-Za-z0-9]*\.shtml)', re.I)
while todo:
    name = todo.pop(0)
    if name in done: continue
    path = os.path.join(cache, name)
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        r = subprocess.run(["curl", "-sS", "-m", "60", "-o", path, "-w", "%{http_code}", base + name],
                           capture_output=True, text=True)
        code = r.stdout.strip()
        print(name, code, os.path.getsize(path) if os.path.exists(path) else 0, r.stderr.strip()[:80])
        time.sleep(1.0)
        if code != "200":
            if os.path.exists(path): os.remove(path)
            done.append(name); continue
    done.append(name)
    t = open(path, encoding="latin-1").read()
    for l in pat.findall(t):
        l = l.split("/")[-1]
        if l not in done and l not in todo: todo.append(l)
print("pages:", len([d for d in done if os.path.exists(os.path.join(cache, d))]))
