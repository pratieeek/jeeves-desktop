"""Safe, allow-listed PC actions for Jeeves Desktop (Linux + Windows)."""
import os, platform, re, shutil, subprocess, webbrowser
from datetime import datetime
from pathlib import Path
from urllib.parse import quote_plus, urlparse

APPS = {
 "browser": {"linux":["xdg-open","https://example.com"],"windows":["cmd","/c","start","","https://example.com"]},
 "files": {"linux":["xdg-open",str(Path.home())],"windows":["explorer",str(Path.home())]},
 "terminal": {"linux":["gnome-terminal"],"windows":["cmd","/c","start","cmd"]},
 "calculator": {"linux":["gnome-calculator"],"windows":["calc"]},
 "settings": {"linux":["gnome-control-center"],"windows":["cmd","/c","start","ms-settings:"]},
 "youtube": {"linux":["xdg-open","https://youtube.com"],"windows":["cmd","/c","start","","https://youtube.com"]},
 "github": {"linux":["xdg-open","https://github.com"],"windows":["cmd","/c","start","","https://github.com"]},
}
BLOCKED = re.compile(r"\b(delete|format|shutdown|restart|password|sudo|rm -rf|pay|buy|send money)\b",re.I)

def os_name(): return "windows" if platform.system()=="Windows" else "linux"
def _run(cmd):
    if shutil.which(cmd[0]) is None and os_name()=="linux": return f"{cmd[0]} not found"
    subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); return "Done"

def normalize(t:str)->str:
    """Hinglish -> English command (original mapping)."""
    t=re.sub(r"\b(kholo|khol do|kholna)\b","open",t)
    t=re.sub(r"\b(search karo|dhundo|dhoondo)\b","search",t)
    t=t.replace("samay kya hai","time").replace("time kya hai","time").replace("kitne baje","time")
    t=t.replace("battery kitni hai","battery").replace("battery kitni","battery")
    t=t.replace("awaaz badhao","volume up").replace("awaz badhao","volume up")
    t=t.replace("awaaz kam karo","volume down").replace("awaz kam karo","volume down")
    t=t.replace("screenshot lo","screenshot").replace("screenshot le lo","screenshot")
    # Hindi word order: "youtube open" -> "open youtube"
    m=re.match(r"(\w+) open$",t)
    if m and m.group(1) in APPS: t=f"open {m.group(1)}"
    m=re.match(r"(.+) search$",t)
    if m: t=f"search {m.group(1)}"
    return t

def handle(text:str)->str:
    t=normalize(text.strip().lower())
    if not t: return "Say a command, e.g. 'open youtube' or 'search linux tips'."
    if BLOCKED.search(t): return "Blocked for safety. I don't do destructive, password, payment or shutdown actions."
    if t in ("time","what time is it","what is the time"): return datetime.now().strftime("It is %I:%M %p, %A %d %B %Y")
    if "battery" in t:
        if os_name()=="linux":
            for p in Path("/sys/class/power_supply").glob("BAT*/capacity"):
                return f"Battery {p.read_text().strip()}%"
            return "Battery info not available"
        return "Battery check: open Settings > System > Power"
    m=re.match(r"(?:search|google)(?: for)? (.+)",t)
    if m: webbrowser.open("https://www.google.com/search?q="+quote_plus(m.group(1))); return f"Searching {m.group(1)}"
    m=re.match(r"open (https?://\S+)",t)
    if m:
        u=urlparse(m.group(1));
        if u.scheme in ("http","https"): webbrowser.open(m.group(1)); return "Opening site"
        return "Only http/https sites allowed"
    m=re.match(r"open (.+)",t)
    if m and m.group(1).strip() in APPS:
        return _run(APPS[m.group(1).strip()][os_name()])
    if "volume up" in t or "volume down" in t:
        if os_name()=="linux" and shutil.which("pactl"):
            subprocess.run(["pactl","set-sink-volume","@DEFAULT_SINK@","+5%" if "up" in t else "-5%"],check=False); return "Volume changed"
        return "Use system volume keys on this OS (MVP)"
    if "list files" in t or "my files" in t:
        names=[p.name for p in list(Path.home().iterdir())[:20]]; return "Home: "+", ".join(names)
    if t=="screenshot":
        folder=Path.home()/"Pictures"/"Jeeves"; folder.mkdir(parents=True,exist_ok=True)
        out=folder/(datetime.now().strftime("jeeves-%Y%m%d-%H%M%S")+".png")
        for cmd in (["gnome-screenshot","-f",str(out)],["grim",str(out)],["scrot",str(out)]):
            if shutil.which(cmd[0]):
                r=subprocess.run(cmd,capture_output=True,timeout=15)
                if r.returncode==0 and out.exists(): return f"Screenshot saved: {out}"
        return "Screenshot tool not available on this desktop"
    if t in ("help","commands","madad"): return "Try: open youtube / youtube kholo, search <topic>, time / kitne baje, battery, volume up/down, screenshot lo, list files"
    return "I didn't understand safely. Say 'help'."
