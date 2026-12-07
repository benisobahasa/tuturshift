"""Release the power simulation; re-run with Pilot-0 dev parameters before pre-registration."""
import argparse, pandas as pd
from tuturshift.power import power_table
ap = argparse.ArgumentParser(); ap.add_argument("--baseline", type=float, default=0.53); ap.add_argument("--alpha", type=float, default=0.025)
ap.add_argument("--n-sims", type=int, default=4000); a = ap.parse_args()
t = power_table([(120, 1.0), (120, 2.5), (80, 1.0), (80, 2.5)], baseline=a.baseline, alpha=a.alpha, n_sims=a.n_sims)
df = pd.DataFrame(t); print(df.round(2).to_string(index=False)); df.to_csv("outputs/power_table.csv", index=False)
