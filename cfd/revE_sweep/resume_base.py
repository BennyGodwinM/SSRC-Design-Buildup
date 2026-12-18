import sys; sys.path.insert(0,'.')
import sweep as S
M=0.9; case=S.os.path.join(S.CASES,"revE_win_M090_base"); print("latest",S.latest(case))
S.set_ctl(case,0.056,0.004,start='latestTime',maxco=0.4); S.sh("sed -i 's/purgeWrite [0-9]*;/purgeWrite 3;/' system/controlDict",case)
w=S.mpirun(case); S.post(case,"revE_win_M090_a0_b0",M,0,0,wall_s=w,extra=dict(geometry="tipfins_winner")); print("done",w)
