import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import matplotlib.pyplot as plt
from funcoes_aux.create_sim3tanks import create_sim3tanks
from controle.pid_level_control import pid_level_control



tstart, tstop, Ts = (0, 200, 0.1)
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
tts.Model.InitialCondition = [10, 10, 8]  # igual ao pidLevelControl_test.m do Arllem

# ---- Controlador PID de nivel (pid_level_control, do Arllem) ----
# Valvulas Kp1/Kp2 sempre abertas: quem manda e a vazao Qp1/Qp2 do PID.
tts.Model.ValveSettings.Kp1.OperationMode = 'Open'
tts.Model.ValveSettings.Kp1.EnableControl = False
tts.Model.ValveSettings.Kp2.OperationMode = 'Open'
tts.Model.ValveSettings.Kp2.EnableControl = False
tts.Model.ValveSettings.Kp3.OperationMode = 'Closed'
tts.Model.ValveSettings.Kp3.EnableControl = False

def step_signal(values, times, time_vector):
  
    signal = np.zeros_like(time_vector, dtype=float)
    for k in range(len(times)):
        if k == 0:
            signal[time_vector >= times[k]] = values[k]
        else:
            signal[(time_vector >= times[k - 1]) & (time_vector < times[k])] = values[k - 1]
            signal[time_vector >= times[k]] = values[k]
    return signal


sp_h1 = step_signal([10, 14], [0, 20], time)   # h1: 10 -> 14 em t=20s
sp_h2 = step_signal([10, 16], [0, 60], time)   # h2: 10 -> 16 em t=60s
sp = np.vstack([sp_h1, sp_h2])


tts.Model.FaultSettings.f1.EnableSignal = False  # perda de efetividade em Kp1
quarter = N // 4
idx1 = np.arange(-2 * quarter, 2 * quarter)
f1 = 1 / (1 + np.exp(-(1 / time[quarter]) * idx1))
f1 = np.pad(f1, (0, max(0, N - len(f1))), mode='edge')[:N]

tts.Model.FaultSettings.f2.EnableSignal = False  # perda de efetividade em Kp2
idx2 = np.arange(-3 * quarter, 1 * quarter)
f2 = 1 / (1 + np.exp(-(1 / time[quarter]) * idx2))
f2 = np.pad(f2, (0, max(0, N - len(f2))), mode='edge')[:N]
# ======================================================================

rng = np.random.default_rng(42)

uk = np.zeros((2, N))
yk = np.zeros((5, N))  

print(f'Simulando {N} passos...')
for k in range(1, N):
    if k % 200 == 0:
        print(f'  {k}/{N - 1}')

    tts.Model.FaultSettings.f1.Magnitude = float(np.clip(f1[k], 0, 1))
    tts.Model.FaultSettings.f2.Magnitude = float(np.clip(f2[k], 0, 1))

    tts.Model.ProcessNoise.EnableSignal = False
    tts.Model.ProcessNoise.Magnitude = rng.normal(0, 0.2, 3).tolist()
    tts.Model.MeasurementNoise.EnableSignal = True
    yx = rng.normal(0, 0.5, 3)
    yq = rng.normal(0, 2.5, 10)
    tts.Model.MeasurementNoise.Magnitude = np.concatenate([yx, yq]).tolist()

    u = uk[:, k - 1]
    y, x, q = tts.simulateModel(Qp1=float(u[0]), Qp2=float(u[1]), Qp3=80, Tspan=Ts)

    yk[:, k] = [y[0, 0], y[0, 1], y[0, 8], y[0, 9], y[0, 12]]  # h1,h2,Q13,Q23,Q3

    if k > 1:
        lo = max(0, k - 2)
        ek_past = sp[:, lo:k + 1] - yk[0:2, lo:k + 1]
        uk_past = uk[:, max(0, k - 2):k]
        uk[:, k] = pid_level_control(ek_past, uk_past, Ts)

print('Simulação concluída!\n')

X = tts.getStateVariables()
Q = tts.getFlowVariables()
Y = tts.getSensorMeasurements()
K = tts.getValveSignals()
F = tts.getFaultMagnitudes()
O = tts.getFaultOffsets()
tts.displayModel()

print('\nPlotting Graphs...')
tts.plotLevels()
tts.plotFlows()
tts.plotValves()
tts.plotFaultMagnitudes()
tts.plotFaultOffsets()
plt.show()
