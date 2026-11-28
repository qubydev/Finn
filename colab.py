"""
Google Colab entry point. After cloning:  %run Finn/colab.py
Installs what's missing (Blender, libraries, Poly Haven assets), writes .env from the environment's *_API_KEY
variables, then opens the render app and prints a public link: the gradio share link, or a Cloudflare quick tunnel
(https://….trycloudflare.com, no account needed) when gradio's share server refuses the connection.
"""
import logging, os, re, stat, subprocess, sys, threading, traceback, urllib.request

REPO = os.path.dirname(os.path.abspath(__file__))
CLOUDFLARED = '/content/cloudflared'

if not (os.path.exists('/content/blender/blender') and os.path.exists('/content/blender_args.txt')):
    subprocess.run([sys.executable, os.path.join(REPO, 'src', 'tools', 'colab_setup.py')], check=True)
elif not os.path.isdir(os.path.join(REPO, 'assets', 'polyhaven', 'textures')):
    # Blender is installed but this is a fresh clone (rm -rf Finn removes the textures): fetch them again
    print('Downloading Poly Haven assets (~475 MB) into the fresh clone...', flush=True)
    subprocess.run([sys.executable, os.path.join(REPO, 'src', 'tools', 'fetch_polyhaven.py')], check=True,
                   stdout=subprocess.DEVNULL)
    print('Poly Haven assets ready.', flush=True)

keys = {k: v for k, v in os.environ.items() if k.endswith('_API_KEY')}
if keys:
    with open(os.path.join(REPO, '.env'), 'w', encoding='utf-8') as f:
        f.writelines('%s=%s\n' % kv for kv in keys.items())


def cloudflare_tunnel(port):
    if not os.path.exists(CLOUDFLARED):
        urllib.request.urlretrieve('https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64', CLOUDFLARED)
        os.chmod(CLOUDFLARED, os.stat(CLOUDFLARED).st_mode | stat.S_IEXEC)
    p = subprocess.Popen([CLOUDFLARED, 'tunnel', '--no-autoupdate', '--url', 'http://127.0.0.1:%d' % port],
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    url = None
    for line in p.stdout:
        m = re.search(r'https://[-a-z0-9]+\.trycloudflare\.com', line)
        if m:
            url = m.group(0)
            break
    threading.Thread(target=lambda: [None for _ in p.stdout], daemon=True).start()   # keep draining its log
    return url


class QuietUploadProgress(logging.Filter):
    """Cloudflare passes an upload on only once it has all of it, so gradio's upload-progress check times out
    (harmless: the upload itself goes through). Hide that one traceback."""
    def filter(self, record):
        e = record.exc_info[1] if record.exc_info else None
        return not (e and 'get_upload_progress' in ''.join(traceback.format_tb(e.__traceback__)))


logging.getLogger('uvicorn.error').addFilter(QuietUploadProgress())

# %run reuses the notebook's Python: drop old app code, old gradio servers and old tunnels from a previous run
for m in [m for m in sys.modules if m in ('colab_app', 'sysutil', 'scriptparse')]:
    del sys.modules[m]
sys.path.insert(0, os.path.join(REPO, 'src', 'tools'))
import gradio as gr
gr.close_all()
try:
    subprocess.run(['pkill', '-f', 'cloudflared tunnel'], stderr=subprocess.DEVNULL)
except OSError:
    pass
import colab_app

demo = colab_app.ui().queue(default_concurrency_limit=1)
demo.launch(share=True, show_error=True, inbrowser=False, ssr_mode=False, allowed_paths=[REPO],
            prevent_thread_lock=True, inline=False)
url = demo.share_url or cloudflare_tunnel(demo.server_port)
print('\n' + '=' * 60 + '\n  Finn render:  %s\n' % url + '=' * 60, flush=True)
demo.block_thread()
