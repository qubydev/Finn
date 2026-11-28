"""
One-time setup of a fresh Google Colab machine (or any Linux + NVIDIA box) for rendering from this repo.
  python src/tools/colab_setup.py
Installs: system libraries, Blender 5.3 (/content/blender), headless-EGL config for the NVIDIA driver, gradio + pillow,
the Poly Haven assets (fetch_polyhaven.py). Then renders a tiny EEVEE test to pick a GPU backend that really uses
the NVIDIA GPU, and writes it to /content/blender_args.txt (read by colab_app.py). Safe to re-run: skips what's done.
"""
import json, os, subprocess, sys, time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BVER, BFULL = '5.3', '5.3.0'
BDIR = '/content/blender'
BLENDER = os.path.join(BDIR, 'blender')


def sh(cmd, quiet=True):
    r = subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL if quiet else None, stderr=subprocess.STDOUT if quiet else None)
    if r.returncode:
        raise SystemExit('failed: ' + cmd)


def step(n, msg):
    print('[%d/6] %s' % (n, msg), flush=True)


t0 = time.time()
gpu = subprocess.run('nvidia-smi --query-gpu=name,memory.total --format=csv,noheader', shell=True,
                     capture_output=True, text=True).stdout.strip()
step(1, 'GPU: ' + (gpu or 'none'))
if not gpu:
    raise SystemExit('No GPU on this runtime. In Colab: Runtime > Change runtime type > T4 GPU > Save, then run the cells again.')

step(2, 'system libraries')
sh('apt-get -qq update && apt-get -qq install -y libegl1 libgl1 libxi6 libxxf86vm1 libxfixes3 libxrender1 '
   'libxkbcommon0 libsm6 libice6 libgomp1 ffmpeg')
os.makedirs('/usr/share/glvnd/egl_vendor.d', exist_ok=True)          # let headless EGL find the NVIDIA driver
if not os.path.exists('/usr/share/glvnd/egl_vendor.d/10_nvidia.json'):
    json.dump({'file_format_version': '1.0.0', 'ICD': {'library_path': 'libEGL_nvidia.so.0'}},
              open('/usr/share/glvnd/egl_vendor.d/10_nvidia.json', 'w'))

step(3, 'Blender ' + BFULL)
if not os.path.exists(BLENDER):
    url = 'https://download.blender.org/release/Blender%s/blender-%s-linux-x64.tar.xz' % (BVER, BFULL)
    sh('wget -q %s -O /content/blender.tar.xz' % url)
    sh('mkdir -p %s && tar -xf /content/blender.tar.xz -C %s --strip-components=1 && rm /content/blender.tar.xz' % (BDIR, BDIR))
print('     ' + subprocess.run([BLENDER, '--version'], capture_output=True, text=True).stdout.splitlines()[0])

step(4, 'python packages (gradio, pillow)')
sh('%s -m pip install -q "gradio>=5,<6" pillow' % sys.executable)

step(5, 'Poly Haven assets (CC0 textures / HDRIs / models, ~475 MB, skips what exists)')
sh('%s %s' % (sys.executable, os.path.join(REPO, 'src', 'tools', 'fetch_polyhaven.py')))

step(6, 'GPU render test')
test = ("import bpy,gpu,time\n"
        "sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE'; sc.render.resolution_x=320; sc.render.resolution_y=180\n"
        "sc.render.filepath='/tmp/gpu_test.png'; t=time.time(); bpy.ops.render.render(write_still=True)\n"
        "print('RENDER_OK', round(time.time()-t,1), 's |', gpu.platform.vendor_get(), '|', gpu.platform.renderer_get())\n")
chosen = None
for extra in ([], ['--gpu-backend', 'opengl']):
    out = subprocess.run([BLENDER] + extra + ['-b', '--factory-startup', '--python-expr', test],
                         capture_output=True, text=True).stdout
    line = next((l for l in out.splitlines() if l.startswith('RENDER_OK')), None)
    print('     backend %-8s -> %s' % (' '.join(extra) or 'default', line or 'FAILED'))
    if line and 'llvmpipe' not in line.lower():
        chosen = extra
        break
open('/content/blender_args.txt', 'w').write(' '.join(chosen or []))
if chosen is None:
    raise SystemExit('EEVEE is not running on the GPU. Check the runtime has a GPU; send the output above.')
print('\nREADY in %.0f s. Launch: python %s/colab.py' % (time.time() - t0, REPO))
