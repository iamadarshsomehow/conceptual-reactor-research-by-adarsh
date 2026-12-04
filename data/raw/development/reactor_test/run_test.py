import openmc

# 1. Define Materials
fuel = openmc.Material(name="1")
fuel.add_nuclide("U235", 0.05)
fuel.add_nuclide("U238", 0.95)
fuel.set_density("g/cm3", 19.1)

graphite = openmc.Material(name="2")
graphite.add_element("C", 1.0)
graphite.set_density("g/cm3", 1.7)

materials = openmc.Materials([fuel, graphite])
materials.export_to_xml()

# 2. Define DAGMC Geometry
dag_univ = openmc.DAGMCUniverse("reactor.h5m")

outer_surface = openmc.Sphere(r=100.0, boundary_type="vacuum")
root_cell = openmc.Cell(fill=dag_univ, region=-outer_surface)

geometry = openmc.Geometry([root_cell])
geometry.export_to_xml()

# 3. Define Settings & Source
settings = openmc.Settings()
settings.batches = 10
settings.inactive = 2
settings.particles = 1000
settings.run_mode = "eigenvalue"

source = openmc.IndependentSource()
source.space = openmc.stats.Point((0.0, 0.0, 0.0))
source.energy = openmc.stats.Watt()
settings.source = source

settings.export_to_xml()
