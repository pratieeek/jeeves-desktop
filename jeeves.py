#!/usr/bin/env python3
"""Jeeves Desktop — voice/text PC control, Linux + Windows, stdlib only."""
import argparse, json
from http.server import BaseHTTPRequestHandler, HTTPServer
from jeeves_desktop.engine import run as handle, history
HTML='''<!doctype html><meta charset=utf-8><title>Jeeves Desktop</title>
<style>body{font-family:system-ui;background:#0f172a;color:#fff;display:grid;place-items:center;height:100vh;margin:0}.c{text-align:center;width:min(680px,92vw)}button,input{font-size:20px;padding:14px 20px;border-radius:999px;border:0}input{width:70%}#out{font-size:22px;min-height:60px}</style>
<div class=c><h1>🎙️ Jeeves Desktop</h1><p>Talk to your PC — Linux & Windows. Safe actions only.</p>
<button id=mic>🎤 Speak</button> <input id=t placeholder="open youtube / search linux / time"><button id=go>Go</button><p id=out></p></div>
<script>
async function send(s){out.textContent='…';let r=await fetch('/cmd',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:s})});let j=await r.json();out.textContent=j.reply;speechSynthesis.speak(new SpeechSynthesisUtterance(j.reply))}
go.onclick=()=>send(t.value);t.onkeydown=e=>{if(e.key=='Enter')send(t.value)};
mic.onclick=()=>{let R=window.SpeechRecognition||window.webkitSpeechRecognition;if(!R){out.textContent='Voice needs Chrome/Edge — type instead';return}let r=new R();r.lang='en-IN';r.onresult=e=>{t.value=e.results[0][0].transcript;send(t.value)};r.start();out.textContent='Listening…'};
</script>'''
class H(BaseHTTPRequestHandler):
 def log_message(self,*a): pass
 def do_GET(self): self.send_response(200);self.send_header('Content-Type','text/html');self.end_headers();self.wfile.write(HTML.encode())
 def do_POST(self):
  n=int(self.headers.get('Content-Length',0))
  try: data=json.loads(self.rfile.read(n) or b'{}')
  except Exception: data={}
  steps=[]; reply=handle(str(data.get('text','')),on_step=lambda i,n,s,r: steps.append({'i':i,'n':n,'step':s,'reply':r})) if False else None
  from jeeves_desktop.engine import run as _run
  steps=[]; reply=_run(str(data.get('text','')),on_step=lambda i,n,s,r: steps.append([i,n,s,r]))
  body=json.dumps({'reply':reply,'steps':steps,'history':history(10)}).encode()
  self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(body)
def main():
 p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8770);p.add_argument('--self-test',action='store_true');a=p.parse_args()
 if a.self_test: print(handle('time'));print(handle('help'));print(handle('delete everything'));return
 print(f'Jeeves Desktop http://127.0.0.1:{a.port}');HTTPServer(('127.0.0.1',a.port),H).serve_forever()
if __name__=='__main__': main()
