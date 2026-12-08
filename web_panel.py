import os,json,time,signal,subprocess
from urllib.parse import urlparse,parse_qs
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
HOST="203.0.113.10";PORT=9608;TOKEN=os.environ.get("BOT_CTRL_TOKEN","akhkin96")
BOTS={"relay":{"script":"/path/to/robot_v2_demo/relay/relay_main.py","cwd":"/path/to/robot_v2_demo/relay","log":"/path/to/robot_v2_demo/relay/relay_live.log"},"demoplat":{"script":"/path/to/robot_v2_demo/demoplat/demo_check_bot.py","cwd":"/path/to/robot_v2_demo/demoplat","log":"/path/to/robot_v2_demo/demoplat/choice_live.log"}}
def pids(sp):
 try: out=subprocess.check_output(["pgrep","-f",sp],text=True)
 except subprocess.CalledProcessError: return []
 mp=os.getpid(); return sorted({int(x.strip().split()[0]) for x in out.splitlines() if x.strip() and int(x.strip().split()[0])!=mp})
def st(b): x=pids(BOTS[b]["script"]); return {"bot":b,"running":bool(x),"pids":x}
def up(b):
 c=BOTS[b]; x=pids(c["script"])
 if x: return {"bot":b,"status":"already_running","running":True,"pids":x}
 lf=open(c["log"],"a",buffering=1,encoding="utf-8"); env=os.environ.copy(); env["PYTHONUNBUFFERED"]="1"
 pr=subprocess.Popen(["python3","-u",c["script"]],cwd=c["cwd"],stdout=lf,stderr=subprocess.STDOUT,env=env,start_new_session=True)
 time.sleep(0.8); x=pids(c["script"]) or ([pr.pid] if pr.poll() is None else [])
 return {"bot":b,"status":"started","running":bool(x),"pids":x}
def dn(b):
 c=BOTS[b]; x=pids(c["script"])
 if not x: return {"bot":b,"status":"already_stopped","running":False,"pids":[]}
 for i in x:
  try: os.kill(i,signal.SIGTERM)
  except ProcessLookupError: pass
 dl=time.time()+4.0
 while time.time()<dl and pids(c["script"]): time.sleep(0.2)
 for i in pids(c["script"]):
  try: os.kill(i,signal.SIGKILL)
  except ProcessLookupError: pass
 time.sleep(0.2); x=pids(c["script"])
 return {"bot":b,"status":"stopped","running":not x,"pids":x}
HTML="""<!doctype html><html><head><meta charset=utf-8><meta name=viewport content=width=device-width,initial-scale=1><title>TG</title><style>body{font-family:-apple-system,sans-serif;background:#111;color:#fff;margin:0;padding:18px}.w{max-width:480px;margin:auto}.c{background:#1b1f27;border:1px solid #2c3340;border-radius:12px;padding:16px;margin-bottom:14px}.t{font-size:17px;font-weight:700;margin-bottom:6px}.m{font-size:13px;color:#9ca3af;margin-bottom:12px}.r{display:flex;gap:10px}button{flex:1;padding:12px;border:0;border-radius:10px;font-size:15px;font-weight:700}.on{background:#16a34a;color:#fff}.off{background:#dc2626;color:#fff}.ref{width:100%;background:#374151;color:#fff}pre{background:#0d1015;padding:10px;border-radius:8px;font-size:12px;color:#93c5fd;overflow:auto}</style></head><body><div class=w><h3>TG 开关</h3><div class=c><div class=t>主转发 (relay)</div><div class=m id="m-relay">读取中...</div><div class=r><button class=on onclick="go('relay','start')">启动</button><button class=off onclick="go('relay','stop')">停用</button></div></div><div class=c><div class=t>查询 (demoplat)</div><div class=m id="m-demoplat">读取中...</div><div class=r><button class=on onclick="go('demoplat','start')">启动</button><button class=off onclick="go('demoplat','stop')">停用</button></div></div><button class=ref onclick="allSync()">刷新状态</button><pre id="log"></pre></div><script>const tok=new URLSearchParams(location.search).get("token")||"";async function api(b,a){const r=await fetch("/api/"+b+"/"+a+"?token="+encodeURIComponent(tok));const d=await r.json();document.getElementById("log").textContent=JSON.stringify(d,null,2);return d}async function sync1(b){const d=await api(b,"status");document.getElementById("m-"+b).textContent=(d.running?"运行中":"已停用")+(d.pids&&d.pids.length?" | PID: "+d.pids.join(", "):"")}async function go(b,a){document.getElementById("m-"+b).textContent=a==="start"?"正在启动...":"正在停用...";await api(b,a);await sync1(b)}async function allSync(){await sync1("relay");await sync1("demoplat")}allSync();</script></body></html>"""
class H(BaseHTTPRequestHandler):
 def log_message(self,*a): pass
 def _s(self,c,ct,t):
  b=t.encode("utf-8"); self.send_response(c); self.send_header("Content-Type",ct); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
 def do_GET(self):
  u=urlparse(self.path); t=(parse_qs(u.query).get("token") or [""])[0]
  if TOKEN and t!=TOKEN: self._s(401,"application/json; charset=utf-8","{\"error\":\"unauthorized\"}"); return
  p=u.path.rstrip("/") or "/"
  if p=="/": self._s(200,"text/html; charset=utf-8",HTML); return
  pts=[x for x in p.split("/") if x]
  if len(pts)==3 and pts[0]=="api" and pts[1] in BOTS and pts[2] in ("status","start","stop"):
   b,a=pts[1],pts[2]; res=st(b) if a=="status" else (up(b) if a=="start" else dn(b))
   self._s(200,"application/json; charset=utf-8",json.dumps(res,ensure_ascii=False)); return
  self._s(404,"application/json; charset=utf-8","{\"error\":\"not_found\"}")
if __name__=="__main__": print("Web panel listening on http://203.0.113.10:9608",flush=True); ThreadingHTTPServer((HOST,PORT),H).serve_forever()
