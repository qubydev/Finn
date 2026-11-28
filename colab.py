"""
Google Colab entry point. After cloning:  %run Finn/colab.py
Installs what's missing (Blender, libraries, Poly Haven assets), writes .env from the environment's *_API_KEY
variables, then opens the render app with a gradio share link (launched in the notebook kernel, SSR off).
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

colab_app.ui().queue(default_concurrency_limit=1).launch(
    share=True, debug=True, show_error=True, inbrowser=False, ssr_mode=False, allowed_paths=[REPO])
