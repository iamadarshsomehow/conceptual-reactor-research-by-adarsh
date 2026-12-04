import cadquery as cq
from cadquery import importers
from cad_to_dagmc import CadToDagmc

step = importers.importStep("Part Studio 1.step")

solids = step.solids().vals()

print(f"Found {len(solids)} solids")

model = CadToDagmc()

model.add_cadquery_object(
    cadquery_object=solids[0],
    material_tags=["Natural Uranium"]
)

model.add_cadquery_object(
    cadquery_object=solids[1],
    material_tags=["Graphite"]
)

model.export_dagmc_h5m_file(
    filename="reactor_dagmc.h5m"
)

print("DONE")
