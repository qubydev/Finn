"""
Live progress view (replaces `watch -n 2 cat .../progress.txt`, works on Windows too). Ctrl+C to stop.
  python src/tools/watch.py <project>/<partN>          -> projects/<project>/<partN>/renders/progress.txt
  python src/tools/watch.py <any/progress/file.txt>
"""
import os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
a = sys.argv[1]
path = a if os.path.isfile(a) else os.path.join(ROOT, 'projects', a, 'renders', 'progress.txt')
every = float(sys.argv[2]) if len(sys.argv) > 2 else 2
try:
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')
        print(time.strftime('%H:%M:%S'), path, '\n')
        try:
            print(open(path, encoding='utf-8', errors='replace').read())
        except OSError:
            print('(no progress file yet)')
        time.sleep(every)
except KeyboardInterrupt:
    pass
