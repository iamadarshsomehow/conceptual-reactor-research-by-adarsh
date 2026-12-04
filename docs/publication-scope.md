# Publication scope

Included material covers final workflow source, compact result data, figures, explanatory documentation, selected development source files, the historical STEP CAD exports requested for the version archive, the research paper (`paper/`), and the retained run data the paper is built from (`data/raw/`: OpenMC statepoints, `summary.h5` and `model.xml` files, and the DAGMC `.h5m` meshes).

The following are deliberately excluded pending separate review:

- generated STL meshes and VTK exports (regenerable from the committed `.h5m` meshes and statepoints);
- `tallies.out` text dumps (regenerable from the statepoints);
- virtual environments, build directories, third-party source clones, and caches;
- credentials, SSH material, personal configuration, and local paths;
- uncurated trial-and-error directories.

The GitHub repository is private while detailed geometry and inputs remain under publication review.
