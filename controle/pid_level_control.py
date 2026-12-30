import numpy as np


def pid_level_control(ek_past, uk_past, Ts):
   
    e1_k, e1_k_1, e1_k_2 = ek_past[0, 2], ek_past[0, 1], ek_past[0, 0]
    e2_k, e2_k_1, e2_k_2 = ek_past[1, 2], ek_past[1, 1], ek_past[1, 0]

    u1_k_2 = uk_past[0, 0]
    u2_k_2 = uk_past[1, 0]

    u_min, u_max = 0, 120  

    Kp, Ki, Kd = 5, 10, 0.05
    Ti = Kp / Ki
    Td = Kd / Kp

   
    a0 = Kp * (1 + Ts / (2 * Ti) + 2 * Td / Ts)
    a1 = Kp * (Ts / Ti - 4 * Td / Ts)
    a2 = Kp * (-1 + Ts / (2 * Ti) + 2 * Td / Ts)

    u1 = u1_k_2 + a0 * e1_k + a1 * e1_k_1 + a2 * e1_k_2
    u1 = min(u_max, max(u_min, u1))

    u2 = u2_k_2 + a0 * e2_k + a1 * e2_k_1 + a2 * e2_k_2
    u2 = min(u_max, max(u_min, u2))

    return np.array([u1, u2])
