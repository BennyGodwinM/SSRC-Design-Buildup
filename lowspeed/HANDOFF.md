# Low-speed aero (VLM + DUST)
Run: `cd src && python3 -m ssrc.lowspeed.analyze && python3 -m ssrc.lowspeed.perf && python3 -m ssrc.lowspeed.dust_reve && python3 -m ssrc.lowspeed.figs`. Outputs: analysis/lowspeed/*.json, lowspeed/figs, lowspeed/dust, lowspeed/chapter.json.
DUST 0.7.2: `git clone https://public.gitlab.polimi.it/DAER/dust.git`; apt gfortran libhdf5-serial-dev libcgns-dev libopenblas-dev; `cmake -DCMAKE_BUILD_TYPE=Release -DWITH_PRECICE=NO ..`; set DUST_BIN. Do not use mesh_symmetry on the 64 deg delta (sewing error): decks use full-span parametric lattices. Fin gives NaN.
DUST is potential flow (no vortex lift/stall): result is 7-19 % lower CL than VLM. Next: separated-flow CFD of canard stall, body lift, gear/scrape geometry.
