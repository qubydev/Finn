"""
Google Colab entry point. After cloning:  %run Finn/colab.py
Installs what's missing (Blender, libraries, Poly Haven assets), writes .env from the environment's *_API_KEY
variables, then opens the render app: gradio share link, or Colab's port proxy when the share server fails (needs %run).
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

demo = colab_app.ui().queue(default_concurrency_limit=1)
demo.launch(share=True, show_error=True, inbrowser=False, ssr_mode=False, allowed_paths=[REPO], prevent_thread_lock=True)
if not demo.share_url:
    try:
        from google.colab import output
        from google.colab.output import eval_js
        print('Gradio share link failed, using Colab\'s proxy instead:')
        print(eval_js('google.colab.kernel.proxyPort(%d)' % demo.server_port))
        output.serve_kernel_port_as_window(demo.server_port, anchor_text='Open Finn render')
    except Exception as e:
        print('No share link and no Colab proxy (%s). Run this with %%run in a Colab notebook.' % e)
demo.block_thread()
