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
- [ ] Update the **News** section in the README file with the release highlights and delete the previous highlights. If other sections should be changed, update them accordingly.
- [ ] Update the library version and release date in the citation file `CITATION.cff`

### Dependencies and metadata

- [ ] Check compatibility with `TILMediaWrapper` and update the TFS library version in `TILMediaWrapper/package.mo`.
- [ ] If the MSL version changed, update the `Modelica` `versionSpecifier` in `.impact/project.json`.
- [ ] If the MSL version changed, update the Modelica version in `TILMediaWrapper/package.mo` and check for compatibility.

### Model conversion

- [ ] Check whether a conversion script is required.
- [ ] If not required, add `noneFromVersion="x.y.z"` in `package ThermofluidStream annotation(conversion())`
- [ ] If required, implement and include the conversion script, see `package ThermofluidStream annotation(conversion())`.

### Final checks

- [ ] Run regression tests and verify compatibility with the latest version of Dymola.
- [ ] Run regression tests and verify compatibility with the latest version of OpenModelica.

- [ ] Verify version consistency across the library and its dependencies.

### After the release

- [ ] If the new TFS release introduced changes to existing regression reference files or new models requiring additional reference files, create a corresponding tag in ThermofluidStream-Regression to mark the reference files associated with this TFS release.
- [ ] Update the table in the `ThermofluidStream-Regression` README to include the new TFS release tag and, if applicable, the corresponding `ThermofluidStream-Regression` tag. 

## Release Notes
<!-- Insert the content of the release notes, breaking changes or migration notes for the new version here. -->