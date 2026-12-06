import glob
import os
import openmc

xs_files = glob.glob("**/cross_sections.xml", recursive=True)
assert len(xs_files) > 0, "cross_sections.xml табылмады!"
os.environ["OPENMC_CROSS_SECTIONS"] = os.path.abspath(xs_files[0])

fuel = openmc.Material(name="UO2")
fuel.add_nuclide("U235", 0.045)
fuel.add_nuclide("U238", 0.955)
fuel.add_nuclide("O16", 2.0)
fuel.set_density("g/cm3", 10.0)

water = openmc.Material(name="Water")
water.add_nuclide("H1", 2.0)
water.add_nuclide("O16", 1.0)
water.set_density("g/cm3", 1.0)
water.add_s_alpha_beta("c_H_in_H2O")

materials = openmc.Materials([fuel, water])
materials.export_to_xml()

fuel_sphere = openmc.Sphere(r=10.0)
outer_sphere = openmc.Sphere(r=50.0, boundary_type="vacuum")

fuel_cell = openmc.Cell(name="Fuel cell", fill=fuel, region=-fuel_sphere)
water_cell = openmc.Cell(name="Water cell", fill=water, region=+fuel_sphere & -outer_sphere)

geometry = openmc.Geometry([fuel_cell, water_cell])
geometry.export_to_xml()

settings = openmc.Settings()
settings.run_mode = "eigenvalue"
settings.batches = 30
settings.inactive = 10
settings.particles = 2000
settings.export_to_xml()

openmc.run()

sp_files = sorted(glob.glob("statepoint.*.h5"))
with openmc.StatePoint(sp_files[-1]) as sp:
    k_eff = sp.keff
    print(f"k-effective = {k_eff.nominal_value:.5f} +/- {k_eff.std_dev:.5f}")
