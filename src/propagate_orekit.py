import math
import csv
import orekit_jpype as orekit

# 1. Avvia la JVM e carica i dati ufficiali Orekit
vm = orekit.initVM()
from orekit_jpype.pyhelpers import setup_orekit_curdir, download_orekit_data_curdir
import os

if not os.path.exists("orekit-data.zip"):
    download_orekit_data_curdir("orekit-data.zip")
setup_orekit_curdir("orekit-data.zip")

from org.orekit.time import AbsoluteDate, TimeScalesFactory
from org.orekit.frames import FramesFactory
from org.orekit.orbits import KeplerianOrbit, PositionAngleType, OrbitType
from org.orekit.propagation import SpacecraftState
from org.orekit.propagation.numerical import NumericalPropagator
from org.orekit.forces.gravity import NewtonianAttraction
from org.hipparchus.ode.nonstiff import DormandPrince853Integrator
from org.hipparchus.geometry.euclidean.threed import Vector3D

# 2. Parametri iniziali identici a GMAT (in unità SI: metri e radianti)
mu = 398600.4415e9  # m^3/s^2
utc = TimeScalesFactory.getUTC()
initial_date = AbsoluteDate(2026, 1, 1, 12, 0, 0.0, utc)
frame = FramesFactory.getEME2000()

a = 6878137.0                 # m (SMA)
e = 0.001                     # Eccentricità
i = math.radians(51.6)        # Inclinazione
omega = math.radians(0.0)     # Argomento del perigeo (AOP)
raan = math.radians(0.0)      # Ascensione retta nodo ascendente (RAAN)
ta = math.radians(0.0)        # Anomalia vera (TA)

initial_orbit = KeplerianOrbit(
    a, e, i, omega, raan, ta,
    PositionAngleType.TRUE, frame, initial_date, mu
)
initial_state = SpacecraftState(initial_orbit)

# 3. Integratore numerico Dormand-Prince 8(5,3)
min_step = 0.001
max_step = 1000.0
position_tolerance = 1.0e-5  # metri
tolerances = NumericalPropagator.tolerances(
    position_tolerance, initial_orbit, OrbitType.CARTESIAN
)
integrator = DormandPrince853Integrator(
    min_step, max_step, tolerances[0], tolerances[1]
)

propagator = NumericalPropagator(integrator)
propagator.setOrbitType(OrbitType.CARTESIAN)
propagator.setInitialState(initial_state)

# Solo attrazione Newtoniana puntiforme (Degree=0, Order=0)
propagator.addForceModel(NewtonianAttraction(mu))

# 4. Propagazione per 24 ore (86400 s) con passo di 60 s
duration = 86400.0
step = 60.0
output_file = "data/outputs/orekit_two_body.csv"

with open(output_file, mode="w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["ElapsedSecs", "X_km", "Y_km", "Z_km", "VX_kms", "VY_kms", "VZ_kms"])
    
    t = 0.0
    while t <= duration:
        current_date = initial_date.shiftedBy(t)
        state = propagator.propagate(current_date)
        pv = state.getPVCoordinates(frame)
        pos = pv.getPosition()
        vel = pv.getVelocity()
        
        # Converti da metri a km per confrontare direttamente con GMAT
        writer.writerow([
            t,
            pos.getX() / 1000.0, pos.getY() / 1000.0, pos.getZ() / 1000.0,
            vel.getX() / 1000.0, vel.getY() / 1000.0, vel.getZ() / 1000.0,
        ])
        t += step

print(f"Fatto! Dati salvati in {output_file}")