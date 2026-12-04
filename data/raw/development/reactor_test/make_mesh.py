import gmsh

gmsh.initialize()
gmsh.option.setNumber("General.Terminal", 1)

gmsh.model.add("reactor")

gmsh.merge("Part Studio 1.step")

# Physical volume 1 = U-235 fuel
fuel = gmsh.model.addPhysicalGroup(3, [1])
gmsh.model.setPhysicalName(3, fuel, "U235_Fuel")

# Physical volume 2 = graphite moderator
graphite = gmsh.model.addPhysicalGroup(3, [2])
gmsh.model.setPhysicalName(3, graphite, "Graphite_Moderator")

# Generate tetrahedral mesh
gmsh.model.mesh.generate(3)

gmsh.option.setNumber("Mesh.MshFileVersion", 2.2)
gmsh.write("reactor_physical.msh")

gmsh.finalize()
