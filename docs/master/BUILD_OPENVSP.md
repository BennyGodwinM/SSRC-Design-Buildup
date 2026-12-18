# Building the tools (verified 2026-12-18, Ubuntu 24.04 container)

**OpenVSP 3.57.1, headless with Python API and VSPAERO.** No prebuilt binary was reachable; build from source (all third-party libraries are bundled in the repo's `Libraries/`):

    git clone --depth 1 https://github.com/OpenVSP/openvsp && apt-get install -y swig libxml2-dev
    export LC_ALL=C.UTF-8 LANG=C.UTF-8           # without this the bundled angelscript zip fails to extract
    cmake -S openvsp/SuperProject -B build -DCMAKE_BUILD_TYPE=Release -DVSP_NO_GRAPHICS=true -DVSP_NO_HELP=true -DVSP_NO_DOC=true -DVSP_NO_PYDOC=true -DCMAKE_INSTALL_PREFIX=$HOME/vspinstall -DVSP_ENABLE_OPENAXIS=OFF
    make -j4 -C build        # ~15 min on 4 cores; a late "copy_package" error is harmless, $HOME/vspinstall is complete

Point `VSP_HOME` at the install dir (default `/home/user/vspinstall`); `ssrc.master.vspenv` adds `python/openvsp`, `openvsp_config`, `degen_geom`, `utilities` to `sys.path`.

**FreeCAD 26.3** from conda-forge: `micromamba create -n fc -c conda-forge freecad`, then `FREECADCMD=<env>/bin/freecadcmd`.

## Commands
    cd src
    python3 -m ssrc.master.interface      # params -> geom/ssrc_master.json
    python3 -m ssrc.master.build_all      # + OpenVSP model, FreeCAD doc, CFD STL, wave drag / area rule
    python3 -m ssrc.master.vspaero_run    # VLM, M0.3 and M0.8
    python3 -m ssrc.master.check_regen    # perturb params, regenerate, assert (exit 1 on failure); --no-vsp --no-freecad for CadQuery-only
    python3 -m ssrc.master.figs           # FIG 1.x and models/master/chapter.json

## OpenVSP sets (explicit; SET_ALL cannot be edited)
3 lifting surfaces (thin, VSPAERO), 4 fuselage only, 6 area-rule equivalent airframe, 7 propulsion (duct + engine, visual), 8 blunt solid airframe (CompGeom, WaveDrag), 9 closed equivalent fuselage only (VSPAERO thick body).

## FreeCAD
`models/freecad/ssrc1_revE.FCStd` is expression-driven: ~730 property expressions bind circles (fuselage, duct), sketch constraints (wing/canard/fin sections), placements, engine, fuel boxes and wheels to the `Params` spreadsheet. Edit a cell, then force-recompute (Ctrl+Shift+R). `gen_freecad.check_expressions()` edits six cells headlessly and asserts volumes/extents follow (wing span, t/c, canard position, engine diameter, wheel radius, fuselage length). Legs are fixed (gear workstream file). Design changes still start in `params/ssrc1_revE.json`; regenerate to refresh the spreadsheet values.

## Known limits
- VSPAERO crashes (`free(): invalid pointer`) on the blunt fuselage + wing-root mesh; with the closed inlet-removed equivalent fuselage (set 9) it runs but gives non-physical CL(alpha) (models/openvsp/vspaero_with_body_attempt.json), so vspaero_run uses the thin lifting surfaces only (`--body` reproduces the attempt). Valid for M<1 only; its static margin ignores the fuselage, so do not use it (the CFD-calibrated value in reve.py is the reference).
- OpenVSP WaveDrag on the blunt solid body is dominated by the flat nose/base faces; use the equivalent airframe (set 6).
- The OpenVSP and FreeCAD models are OML, duct, engine envelope, elevon, gear and fuel annulus boxes; no structure or systems.
- In headless FreeCAD, touch expression-bound objects after editing a cell (done in the check script).
