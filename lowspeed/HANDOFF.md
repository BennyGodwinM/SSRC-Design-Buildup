# Low-speed aero (VLM now, DUST pending)
Run: `cd src && python3 -m ssrc.lowspeed.analyze && python3 -m ssrc.lowspeed.perf && python3 -m ssrc.lowspeed.figs && python3 -m ssrc.lowspeed.dust_reve`. Outputs: analysis/lowspeed/*.json, lowspeed/figs, lowspeed/dust decks, lowspeed/chapter.json.
DUST was never run (not installed; fetching source was blocked by auto mode). Next: build DUST, run decks, compare CL_alpha (VLM 2.31/rad whole aircraft at M0.15), check canard stall and nonlinear wake. Body lift is missing from the lattice.
