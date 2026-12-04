import openmc
import numpy as np
import matplotlib.pyplot as plt

sp = openmc.StatePoint("statepoint.20.h5")
tally = sp.get_tally(name="V10_V3_flux")

data = tally.mean.ravel()
flux = data.reshape((20, 20, 20))

# Middle Z plane
z = flux.shape[2] // 2
slice_xy = flux[:, :, z]

# V10 V3 DAGMC bounding box
xmin, ymin, zmin = -12.68727016, -14.64999962, -2.5
xmax, ymax, zmax =  12.68727016,  14.64999962, 37.5

plt.figure(figsize=(8, 6))
plt.imshow(
    slice_xy.T,
    origin="lower",
    extent=[xmin, xmax, ymin, ymax],
    aspect="equal"
)

plt.colorbar(label="Flux")
plt.xlabel("X (cm)")
plt.ylabel("Y (cm)")
plt.title("V10 V3 — XY Mid-Plane Flux")

plt.tight_layout()
plt.savefig("V10_V3_flux_XY.png", dpi=200)
plt.show()

sp.close()
