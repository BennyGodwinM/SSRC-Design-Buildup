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

## Known limits
- VSPAERO crashes (`free(): invalid pointer`) on the thick fuselage + wing-root mesh; the run uses the lifting surfaces only (no body, so its static margin of about 55-61 % c is NOT usable; the CFD-calibrated model in reve.py is). Valid for M<1 only.
- OpenVSP WaveDrag on the blunt solid body is dominated by the flat nose/base faces; use the `AreaRuleEquivalent` set (inlet removed, closed).
- The OpenVSP and FreeCAD models have no inlet duct, engine or internals; OML only.
- FreeCAD document = generated shapes + a parameter spreadsheet (not expression-driven features); regeneration is the link.
