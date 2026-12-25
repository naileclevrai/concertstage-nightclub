"""modeles_club.py : branche le decor de PERIGEE (tools/club/modeles_*.py) sur genere.py. Une famille de plus dans club est prise toute seule. Voir club/INTEGRATION.md."""
import glob, importlib, os, sys
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'club'); C in sys.path or sys.path.insert(1, C)
for p in sorted(glob.glob(C + '/modeles_*.py')): importlib.import_module(os.path.basename(p)[:-3])
