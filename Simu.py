import numpy as np
import math


# Basic Setting
Earth_Radius = 6400 * 1e3
Sat_Radius = 27000 * 1e3       # the radius where GNSS sats fly
Leo_Radius = 7000 * 1e3        # the radius where LEO sats fly
Clk_Noise = 9000               # variance of white noise model for clk offset
Code_Noise = 0.6               # variance of white noise model for pseudorange


def generate_uniform_on_sphere(radius, n, dim=3):
    '''
    generate n points on a unit sphere on dim-space. default: 3
    :return: [[pos1], [pos2], ...]
    '''
    points = np.random.normal(0, 1, (n, dim))
    norms = np.linalg.norm(points, axis=1, keepdims=True)
    points_on_sphere = radius * points / norms
    return points_on_sphere


def generate_rec_pos_clk(is_fix_random_seed=True):
    '''
    :param is_fix_random_seed:
    :return: rec pos, rec clk
    '''
    if is_fix_random_seed:
        np.random.seed(1)
    # Randomize rec coordinates and clk offset
    rec_pos = generate_uniform_on_sphere(Leo_Radius, 1)
    rec_pos = rec_pos[0]                                               # [x_rec, y_rec, z_rec]
    rec_clk = np.random.normal(0, 9000)                                # rec_clk
    return rec_pos, rec_clk


def generate_sat_pos_clk(sat_num, is_fix_random_seed=True):
    '''
    :param n: number of sat
    :return: sat pos, sat clk
    '''
    if is_fix_random_seed:
        np.random.seed(1)

    # Randomize sat coordinates and clk offset
    sats_pos = generate_uniform_on_sphere(Sat_Radius, sat_num)         # [[pos1], [pos2], ...]
    sats_clk = np.random.normal(0, 9000, (sat_num, 1))
    sats_clk = [sats_clk[i][0] for i in range(len(sats_clk))]          # [clk1, clk2, ...]

    return sats_pos, sats_clk


def generate_obs(sat_pos, sats_clk, rec_pos, rec_clk, is_fix_random_seed=True):
    '''
    :param sat_pos: [[pos1], [pos2], ...]
    :param sats_clk: [clk1, clk2, ...]
    :param rec_pos: [x, y, z]
    :param rec_clk: clk
    :param is_fix_random_seed:
    :return: [obs1, obs2, ...]
    '''
    if is_fix_random_seed:
        np.random.seed(1)

    # Randomize pseudorange noises
    sat_num = len(sat_pos)
    code_noises = np.random.normal(0, Code_Noise, (sat_num, 1))
    code_noises = [code_noises[i][0] for i in range(len(code_noises))]    # [noise1, noise2, ...]
    pseudoranges = []
    for i in range(sat_num):
        rho = np.linalg.norm(sat_pos[i] - rec_pos)
        pseudoranges.append(rho + rec_clk - sats_clk[i] + code_noises[i])

    return pseudoranges


def judge_visible(pos_rec, pos_sat):
    '''
    judge whether the sat is visible to the rec
    pos_rec: position of a rec
    pos_sat: position of a sat
    '''
    r_s = np.linalg.norm(pos_sat)
    r_r = np.linalg.norm(pos_rec)

    theta = math.asin(Earth_Radius / r_s)
    theta = np.degrees(theta)
    beta = math.acos(Earth_Radius / r_r)
    beta = np.degrees(beta)

    alpha_cos = np.dot(np.array(pos_rec), np.array(pos_sat)) / r_r / r_s
    alpha = math.acos(alpha_cos)
    alpha = np.degrees(alpha)

    if alpha < 90 + beta - theta:
        return 1
    else:
        return 0


def sphere_point_define(r, phi, theta):
    """
    phi: zenith
    theta: azimuth
    """
    x = r * np.sin(phi) * np.cos(theta)
    y = r * np.sin(phi) * np.sin(theta)
    z = r * np.cos(phi)
    return x, y, z


def define_sphere(ori, r):
    '''
    define a sphere
    :param ori:
    :param r:
    :return: [[x], [y], [z]]
    '''
    sphere = [[], [], []]
    for phi in np.linspace(0, np.pi, 50):
        for theta in np.linspace(0, 2*np.pi, 100):
            x, y, z = sphere_point_define(r, phi, theta)
            x += ori[0]
            y += ori[1]
            z += ori[2]
            sphere[0].append(x)
            sphere[1].append(y)
            sphere[2].append(z)
    return sphere


if __name__ == '__main__':
    print('test the script')
    generate_sat_pos_clk(5)


