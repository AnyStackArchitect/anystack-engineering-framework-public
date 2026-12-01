# Bundled third-party software

- SlopVac 2.11.0 by Sjors Robroek, Apache-2.0. Source provided by user as the upstream source distribution `slopvac-2.11.0.tar.gz`, SHA-256 `2e5de60c04037eb403934e2b1270fd0d4398d0e5f3b61c490d8534e6ef5d9013`. Source remains unmodified in `assets/src/slopvac`.
- Vale 3.24.0 is provisioned separately by the operator. The original upstream MIT notice remains here for reference. The release archive and its linked dependencies are outside this distribution.
- Vendored CPython 3.13 dependencies retain their original wheel license and attribution files. Versions and integrity pins are in the offline manifest.
- The original v1.0.0 CPython runtime was removed from v1.0.1. The Python license is retained for historical reference. The operator supplies the interpreter, and the framework does not redistribute that interpreter or its linked libraries.

The [native notices](native/README.txt) accompany the bundled Python extensions. They include LibYAML, Unicode data, Rust standard-library and crate attribution, and wheel build inventories.
