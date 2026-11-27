# trv_scan

Handheld, robot-mountable panoramic LiDAR scanner built from a Livox Mid-360S, an Insta360 X4 and a
Raspberry Pi 5. It records raw material for 3D Gaussian Splatting and metric meshes and provides a
real-time point cloud for navigation.

**Status:** design + first-pass parametric CAD. Nothing has been printed or measured yet.

- Agents: start with [`AGENTS.md`](AGENTS.md).
- Requirements are planned with [Spec Kit](https://github.com/github/spec-kit): see [`specs/ROADMAP.md`](specs/ROADMAP.md).
- System design record: [`docs/design/system_design_spec.md`](docs/design/system_design_spec.md).
- Parameters: [`config/scanner_params.yaml`](config/scanner_params.yaml).

```bash
make setup && make cad && make test
```
