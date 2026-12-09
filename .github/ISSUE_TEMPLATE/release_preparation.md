---
name: Prepare New Release
about: Checklist for preparing a new ThermofluidStream library release
title: "[Release] TFS x.y.z"
labels: ["announcement"]
assignees: ""
---

## Release information

- **Target version:** x.y.z
- **Release type:** Major / Minor / Patch
- **Target release date:** YYYY-MM-DD

## Release preparation checklist

### Version and documentation
- [ ] Create release notes in the ThermofluidStream library (`ThermofluidStream.UsersGuide.ReleaseNotes`).
- [ ] Increase the library version according to semantic versioning.
- [ ] Update the library version in the Dymola library manager script: `ThermofluidStream/Resources/Scripts/Dymola/libraryinfo.mos`.

### Dependencies and metadata

- [ ] Check compatibility with `TILMediaWrapper` and update the TFS library version in `TILMediaWrapper/package.mo`.
- [ ] Update Modelon Impact metadata in `.impact/project.json`

### Model conversion

- [ ] Check whether a conversion script is required.
- [ ] If not required, add `noneFromVersion="x.y.z"` in `package ThermofluidStream annotation(conversion())`
- [ ] If required, implement and include the conversion script, see `package ThermofluidStream annotation(conversion())`.

### Final checks

- [ ] Run regression tests and verify compatibility with the latest version of Dymola.
- [ ] Run regression tests and verify compatibility with the latest version of OpenModelica.

- [ ] Verify version consistency across the library and its dependencies.

## Release Notes
<!-- Insert the content of the release notes, breaking changes or migration notes for the new version here. -->
