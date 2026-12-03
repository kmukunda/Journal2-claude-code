"""Paper 2, Tables 3a and 3b, from the survey form export.
Usage: python irait_table3b_226.py <survey.xlsx>"""
import sys
import numpy as np
import pandas as pd

SCALE = {'strongly disagree': 1, 'disagree': 2, 'neutral': 3, 'somewhat agree': 4, 'strongly agree': 5}
DIMS = ['T', 'E', 'H', 'O', 'M']

df = pd.read_excel(sys.argv[1])
# The 15 items are columns 6-20 of the form export, three per dimension, in T, E, H, O, M order
items = df.iloc[:, 5:20].apply(lambda s: s.astype(str).str.strip().str.lower().map(SCALE))
if items.shape[1] != 15 or items.isna().any().any():
    sys.exit("Check the file: expected 15 item columns with the five agreement labels and no blanks.")

S = np.column_stack([items.iloc[:, 3*i:3*i+3].mean(axis=1) for i in range(5)])
n = len(S)
mean = S.mean(axis=1)
stdi = np.round(S.std(axis=1), 10)      # rounding stops 0.6 being read as 0.6000000000000001
low = S.min(axis=1)

green = (stdi <= 0.35) & (low >= 3.0)
red = ~green & ((stdi > 0.60) | (low < 2.50))
yellow = ~green & ~red

print(f"N = {n}")
for name, m in (("Integrated", green), ("Partially Decoupled", yellow), ("Strongly Decoupled", red)):
    print(f"{name}: {m.sum()} ({100*m.mean():.1f}%), mean {mean[m].mean():.2f}, STDI {stdi[m].mean():.2f}")

floor, wide = low < 2.50, stdi > 0.60
print("\nStrongly Decoupled triggers")
for name, m in (("Floor only", red & floor & ~wide), ("Both", red & floor & wide), ("Dispersion only", red & ~floor & wide)):
    print(f"  {name}: {m.sum()} ({100*m.sum()/red.sum():.1f}%)")

# The largest DDI is always the lowest dimension; report ties and flat profiles separately
is_low = np.isclose(S, low[:, None])
k = is_low.sum(axis=1)
for title, group in (("all profiles", np.ones(n, bool)), ("Strongly Decoupled", red)):
    print(f"\nLowest dimension, {title} (n = {group.sum()})")
    rows = [(d, (group & (k == 1) & is_low[:, j]).sum()) for j, d in enumerate(DIMS)]
    rows += [("Tied lowest", (group & (k > 1) & (k < 5)).sum()), ("All five equal", (group & (k == 5)).sum())]
    for name, c in rows:
        print(f"  {name}: {c} ({100*c/group.sum():.1f}%)")
