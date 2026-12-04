import gmsh

gmsh.initialize()
gmsh.open("Part Studio 1.step")

print("\n3D entities:")
for dim, tag in gmsh.model.getEntities(3):
    name = gmsh.model.getEntityName(dim, tag)
    bbox = gmsh.model.getBoundingBox(dim, tag)
    print(f"Volume {tag}: name={name!r}, bbox={bbox}")

gmsh.finalize()
