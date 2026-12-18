import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# 1. Carica i dati di Orekit
orekit = pd.read_csv("data/outputs/orekit_two_body.csv")

# 2. Carica i dati di GMAT (delimitatore whitespace, salta eventuali righe di intestazione)
gmat_path = "data/outputs/gmat_two_body.txt"
gmat = pd.read_csv(gmat_path, sep=r"\s+")

# Allinea il numero di righe (nel caso uno dei due abbia un passo finale in più/meno)
n = min(len(gmat), len(orekit))
gmat = gmat.iloc[:n].reset_index(drop=True)
orekit = orekit.iloc[:n].reset_index(drop=True)

# 3. Estrai le colonne di posizione (in km)
# Nota: adegua i nomi se nel tuo gmat_two_body.txt sono leggermente diversi (es. SatLEO.EarthMJ2000Eq.X)
cols_x = [c for c in gmat.columns if c.endswith(".X") or c == "X"][0]
cols_y = [c for c in gmat.columns if c.endswith(".Y") or c == "Y"][0]
cols_z = [c for c in gmat.columns if c.endswith(".Z") or c == "Z"][0]

dx_m = (gmat[cols_x] - orekit["X_km"]) * 1000.0
dy_m = (gmat[cols_y] - orekit["Y_km"]) * 1000.0
dz_m = (gmat[cols_z] - orekit["Z_km"]) * 1000.0

err_m = np.sqrt(dx_m**2 + dy_m**2 + dz_m**2)
time_h = orekit["ElapsedSecs"] / 3600.0

print(f"Campioni confrontati: {n}")
print(f"Errore massimo 3D (24h): {err_m.max():.6f} m ({err_m.max()*100:.4f} cm)")
print(f"Errore medio 3D:         {err_m.mean():.6f} m")

# 4. Genera e salva il grafico
os.makedirs("plots", exist_ok=True)
plt.figure(figsize=(10, 5))
plt.plot(time_h, err_m * 100.0, linewidth=1.8, color="#1f77b4", label="Errore posizione 3D")
plt.title("Cross-Validation Two-Body LEO: GMAT vs. Orekit (24 ore)")
plt.xlabel("Tempo [ore]")
plt.ylabel("Differenza di posizione $\\Delta r$ [cm]")
plt.grid(True, linestyle="--", alpha=0.6)
plt.legend()
plt.tight_layout()
plt.savefig("plots/error_two_body.png", dpi=150)
print("Grafico salvato in plots/error_two_body.png")