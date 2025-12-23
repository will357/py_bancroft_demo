import numpy as np

def Minkowski4(a, b):
    '''
    A sub_fun invoked by bancroft
    a0 * b0 + a1 * b1 + a2 * b2 - a3 * b3
    '''
    if len(a) != 4 or len(b) != 4:
        print('the length of the input should equal 4')
        return 0
    val = 0
    for i in range(3):
        val += a[i] * b[i]
    val -= a[3] * b[3]
    return val


def bancroft(sats_pos, sats_meas, W=0):
    '''
    based on sats_pos and sats_meas, obtain rec pos and rec clk
    sats_meas are corrected by sat clock offset
    return: pos, clk, res
    ref: https://doi.org/10.1109/TAES.1985.310538
    '''
    sat_num = len(sats_pos)
    A = np.zeros((sat_num, 4))
    i0 = np.ones((sat_num, 1))
    r = np.zeros((sat_num, 1))
    if type(W) == int:
        W = np.eye(sat_num)
    row = 0
    for i in range(sat_num):
        for j in range(3):
            A[row][j] = sats_pos[i][j]
        A[row][3] = sats_meas[i]
        r[row][0] = Minkowski4(A[row], A[row]) / 2
        row += 1

    B = np.linalg.inv(A.transpose() @ W @ A) @ A.transpose() @ W
    u = B @ i0
    v = B @ r

    # Ex^2 + 2Fa + G = 0
    E = Minkowski4(u, u)[0]
    F = Minkowski4(u, v)[0] - 1
    G = Minkowski4(v, v)[0]

    discriminant = 4 * F ** 2 - 4 * E * G
    root1 = (-2 * F + np.sqrt(discriminant)) / 2 / E
    root2 = (-2 * F - np.sqrt(discriminant)) / 2 / E

    y1 = root1 * u + v
    y2 = root2 * u + v

    rec_pos_est1 = [y1[i][0] for i in range(3)]
    rec_pos_est2 = [y2[i][0] for i in range(3)]

    rec_clk_est1 = -y1[3][0]
    rec_clk_est2 = -y2[3][0]

    pseudorange_pos1 = [0 for i in range(sat_num)]  # recal pseudorange based on estimated rec_pos and rec_clk
    pseudorange_pos2 = [0 for i in range(sat_num)]

    pseudorange_res1 = []
    pseudorange_res2 = []

    for i in range(sat_num):
        rec_sat1 = np.array(rec_pos_est1) - np.array(sats_pos[i])
        rec_sat2 = np.array(rec_pos_est2) - np.array(sats_pos[i])
        pseudorange_pos1[i] = np.linalg.norm(rec_sat1) + rec_clk_est1
        pseudorange_pos2[i] = np.linalg.norm(rec_sat2) + rec_clk_est2

    for i in range(sat_num):
        pseudorange_res1.append(pseudorange_pos1[i] - sats_meas[i])
        pseudorange_res2.append(pseudorange_pos2[i] - sats_meas[i])

    if np.linalg.norm(pseudorange_res1) > np.linalg.norm(pseudorange_res2):
        rec_pos_est = rec_pos_est2
        rec_clk_est = rec_clk_est2
        pseudorange_res = pseudorange_res2
    else:
        rec_pos_est = rec_pos_est1
        rec_clk_est = rec_clk_est1
        pseudorange_res = pseudorange_res1

    return rec_pos_est, rec_clk_est, pseudorange_res