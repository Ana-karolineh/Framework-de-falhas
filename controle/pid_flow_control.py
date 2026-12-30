import numpy as np


def pid_flow_control(ek_past, uk_past, Ts):
   
    e_k, e_k_1, e_k_2 = ek_past[2], ek_past[1], ek_past[0]

    u1_k_2 = uk_past[0, 0]
    u2_k_2 = uk_past[1, 0]

    u_min, u_max = 0, 1  

    Kp, Ki, Kd = 0.05, 0.01, 0.001
    Ti = Kp / Ki
    Td = Kd / Kp

    
    a0 = Kp * (1 + Ts / (2 * Ti) + 2 * Td / Ts)
    a1 = Kp * (Ts / Ti - 4 * Td / Ts)
    a2 = Kp * (-1 + Ts / (2 * Ti) + 2 * Td / Ts)

    u1 = u1_k_2 + a0 * e_k + a1 * e_k_1 + a2 * e_k_2
    u1 = min(u_max, max(u_min, u1))

    u2 = u2_k_2 + a0 * e_k + a1 * e_k_1 + a2 * e_k_2
    u2 = min(u_max, max(u_min, u2))

    return np.array([u1, u2])
