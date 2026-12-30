import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import matplotlib.pyplot as plt
from funcoes_aux.create_sim3tanks import create_sim3tanks
from controle.pid_level_control import pid_level_control

tstart, tstop, Ts = (0, 120, 0.1)
time = np.arange(tstart, tstop + Ts, Ts)
N = len(time)

tts = create_sim3tanks()
tts.setDefaultModel()
tts.Model.PhysicalParam.TankRadius = 5
tts.Model.PhysicalParam.TankHeight = 50
tts.Model.PhysicalParam.PipeRadius = 0.6
tts.Model.PhysicalParam.TransPipeHeight = 30
tts.Model.PhysicalParam.CorrectionTerm = 1
tts.Model.PhysicalParam.GravityConstant = 981
tts.Model.PhysicalParam.PumpMinFlow = 0
tts.Model.PhysicalParam.PumpMaxFlow = 120
tts.Model.InitialCondition = [10, 10, 8]


tts.Model.ValveSettings.Kp1.OperationMode = 'Open'
tts.Model.ValveSettings.Kp1.EnableControl = False
tts.Model.ValveSettings.Kp2.OperationMode = 'Open'
tts.Model.ValveSettings.Kp2.EnableControl = False
tts.Model.ValveSettings.K13.OperationMode = 'Open'
tts.Model.ValveSettings.K13.EnableControl = False
tts.Model.ValveSettings.K23.OperationMode = 'Open'
tts.Model.ValveSettings.K23.EnableControl = False
tts.Model.ValveSettings.K3.OperationMode = 'Open'
tts.Model.ValveSettings.K3.EnableControl = False


sp_h1 = np.where(time < 20, 10.0, 14.0)
sp_h2 = np.where(time < 60, 10.0, 16.0)
sp = np.vstack([sp_h1, sp_h2])


tts.Model.ProcessNoise.EnableSignal = False
tts.Model.MeasurementNoise.EnableSignal = False

uk = np.zeros((2, N))
yk = np.zeros((5, N))  

print(f'Simulando {N} passos...')
for k in range(1, N):
    u = uk[:, k - 1]
    tts.Model.ProcessNoise.Magnitude = [0, 0, 0]
    tts.Model.MeasurementNoise.Magnitude = [0] * 13
    y, x, q = tts.simulateModel(Qp1=float(u[0]), Qp2=float(u[1]), Tspan=Ts)

    yk[:, k] = [y[0, 0], y[0, 1], y[0, 8], y[0, 9], y[0, 12]]  # h1,h2,Q13,Q23,Q3

    if k > 1:
        lo = max(0, k - 2)
        ek_past = sp[:, lo:k + 1] - yk[0:2, lo:k + 1]
        uk_past = uk[:, max(0, k - 2):k]
        uk[:, k] = pid_level_control(ek_past, uk_past, Ts)

    if k % 200 == 0:
        print(f'  {k}/{N - 1}')

print('Simulacao concluida!')

X = tts.getStateVariables()
tts.plotLevels()
tts.plotFlows()
plt.show()
