"""
Google Colab entry point. After cloning:  %run Finn/colab.py
Installs what's missing (Blender, libraries, Poly Haven assets), writes .env from the environment's *_API_KEY
variables, then opens the render app inside the notebook through Colab's own port proxy (no gradio share link).
Outside a notebook (python colab.py) it falls back to a gradio share link.
"""
import os, subprocess, sys

REPO = os.path.dirname(os.path.abspath(__file__))

if not (os.path.exists('/content/blender/blender') and os.path.exists('/content/blender_args.txt')):
    subprocess.run([sys.executable, os.path.join(REPO, 'src', 'tools', 'colab_setup.py')], check=True)

keys = {k: v for k, v in os.environ.items() if k.endswith('_API_KEY')}
if keys:
    with open(os.path.join(REPO, '.env'), 'w', encoding='utf-8') as f:
        f.writelines('%s=%s\n' % kv for kv in keys.items())

sys.path.insert(0, os.path.join(REPO, 'src', 'tools'))
import colab_app

demo = colab_app.ui().queue()
try:
    get_ipython()                                   # noqa: F821  (defined when run with %run in a notebook)
    from google.colab import output
    in_notebook = True
except Exception:
    in_notebook = False

if in_notebook:
    demo.launch(share=False, inline=False, prevent_thread_lock=True, allowed_paths=[REPO], server_port=7860)
    output.serve_kernel_port_as_window(7860, anchor_text='Open Finn render in a new tab')
    output.serve_kernel_port_as_iframe(7860, height=1000)
else:
    demo.launch(share=True, allowed_paths=[REPO])
