# Repository Guidelines

## Project Structure

Start with `README.md` for assembly views and GRBL controller notes. Open
`CNC_Full_Assembly.SLDASM` in SOLIDWORKS to see how the components fit together.

- The repository root contains most editable parts (`.SLDPRT`) and assemblies (`.SLDASM`). Look in `Ball_Bearing_Files/` and `Table_Assembly/` for related components.
- `CNC Plate Step Files/` and `Plate_stp_Files/` contain STEP exports. Check both directories for an existing part before adding an export.
- `3d_prints/` holds printable STL meshes.
- `PDF's and Dimensions/` contains assembly PDFs and dimensioned images.

## Editing and Naming

Keep existing paths and capitalization intact so assembly references and README image links continue to resolve. Use descriptive names with underscores. Match each STEP filename to its source part, as in `CNC_Cutter_Plate.SLDPRT` and `CNC_Cutter_Plate.stp`. Follow the lowercase pattern of `hex_nut_spacer.stl` for new print files.

## Local Checks and Validation

This CAD project has no build script or automated test suite. Validate design changes manually.

1. Rebuild the affected subassembly and the full assembly in SOLIDWORKS. Check for missing references, failed mates, and interference near the changed part.
2. Regenerate affected exports. Reopen each export and compare its dimensions and scale with the source model.
3. Preview changed Markdown and verify that embedded images load.
4. Run `git status --short` to spot unintended changes, especially SOLIDWORKS lock files beginning with `~$`. Run `git diff --cached --stat` to review staged files before committing.

## Commits and Pull Requests

History uses short descriptions without a consistent prefix. Name the component and change in the subject, for example `Update motor plate mounting holes and STEP export`.

In the pull request, explain why the design changed, list affected dimensions and exports, and report which checks you completed. Link related issues and include a dimensioned screenshot for geometry changes so reviewers can assess binary files.
