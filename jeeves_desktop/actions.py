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

# --- v1.0 additions (original): more apps, media, notes, system ---
APPS.update({
 "code": {"linux":["code"],"windows":["cmd","/c","start","","code"]},
 "vscode": {"linux":["code"],"windows":["cmd","/c","start","","code"]},
 "spotify": {"linux":["flatpak","run","com.spotify.Client"],"windows":["cmd","/c","start","","spotify:"]},
 "chrome": {"linux":["xdg-open","https://example.com"],"windows":["cmd","/c","start","","https://example.com"]},
 "brave": {"linux":["brave-origin"],"windows":["cmd","/c","start","","brave"]},
 "whatsapp": {"linux":["xdg-open","https://web.whatsapp.com"],"windows":["cmd","/c","start","","https://web.whatsapp.com"]},
 "gmail": {"linux":["xdg-open","https://mail.google.com"],"windows":["cmd","/c","start","","https://mail.google.com"]},
 "maps": {"linux":["xdg-open","https://maps.google.com"],"windows":["cmd","/c","start","","https://maps.google.com"]},
 "news": {"linux":["xdg-open","https://news.google.com"],"windows":["cmd","/c","start","","https://news.google.com"]},
 "music": {"linux":["xdg-open","https://music.youtube.com"],"windows":["cmd","/c","start","","https://music.youtube.com"]},
 "notepad": {"linux":["gnome-text-editor"],"windows":["notepad"]},
 "notes": {"linux":["gnome-text-editor"],"windows":["notepad"]},
})
_orig_handle = handle
def handle(text:str)->str:
    t = normalize(text.strip().lower())
    if BLOCKED.search(t): return _orig_handle(text)
    # notes: "note buy milk" / "likho buy milk"
    m = re.match(r"(?:note|likho|yaad rakho)[: ]+(.+)", t)
    if m:
        folder = Path.home()/"Documents"/"Jeeves"; folder.mkdir(parents=True, exist_ok=True)
        f = folder/"notes.txt"
        with f.open("a") as fh: fh.write(f"{datetime.now():%Y-%m-%d %H:%M}  {m.group(1)}\n")
        return f"Note saved: {m.group(1)}"
    if t in ("show notes","notes dikhao","my notes"):
        f = Path.home()/"Documents"/"Jeeves"/"notes.txt"
        return f.read_text()[-500:] if f.exists() else "No notes yet. Say: note <text>"
    # media controls via playerctl (Linux)
    media = {"pause":"play-pause","play":"play-pause","resume":"play-pause","next song":"next","next":"next","agla gana":"next","previous song":"previous","pichla gana":"previous","stop music":"stop"}
    if t in media and os_name()=="linux" and shutil.which("playerctl"):
        subprocess.run(["playerctl",media[t]],check=False); return "Media: "+t
    if t in ("mute","chup karo","unmute") and os_name()=="linux" and shutil.which("pactl"):
        subprocess.run(["pactl","set-sink-mute","@DEFAULT_SINK@","toggle"],check=False); return "Mute toggled"
    if "brightness up" in t or "brightness down" in t:
        if shutil.which("brightnessctl"):
            subprocess.run(["brightnessctl","set","+10%" if "up" in t else "10%-"],check=False); return "Brightness changed"
        return "Brightness tool not available"
    if t in ("system","ram","memory","disk","storage","laptop status"):
        try:
            mem = {}
            for line in Path("/proc/meminfo").read_text().splitlines():
                k,v = line.split(":"); mem[k]=int(v.split()[0])//1024
            st = shutil.disk_usage(Path.home())
            return f"RAM {mem.get('MemTotal',0)-mem.get('MemAvailable',0)}/{mem.get('MemTotal',0)} MB, disk free {st.free//2**30} GB"
        except Exception: return "System info not available"
    if t in ("date","aaj ki date","today"):
        return datetime.now().strftime("Today is %A, %d %B %Y")
    if t in ("scroll down","neeche scroll karo","scroll up","upar scroll karo"):
        key = "Page_Down" if ("down" in t or "neeche" in t) else "Page_Up"
        for cmd in (["xdotool","key",key],["wtype","-k",key]):
            if shutil.which(cmd[0]):
                subprocess.run(cmd,check=False); return "Scrolled"
        return "Scroll needs xdotool/wtype (not installed) — use mouse/touchpad"
    m = re.match(r"type (.+)", t)
    if m:
        for cmd in (["xdotool","type","--",m.group(1)],["wtype",m.group(1)]):
            if shutil.which(cmd[0]):
                subprocess.run(cmd,check=False); return "Typed"
        return "Typing needs xdotool/wtype (not installed)"
    if t in ("help","commands","madad"):
        return ("Try: open youtube/code/spotify/whatsapp, youtube kholo, search <topic>, "
                "open youtube and search bgmi, study mode, note <text>, pause/next song, "
                "time/kitne baje, battery, system, volume up, screenshot lo, list files")
    return _orig_handle(text)
