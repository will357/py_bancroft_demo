import Simu
import Bancroft
import matplotlib.pyplot as plt


# whether judging the visibility of satellite
ModeVisible = True

sat_num = 20


if __name__ == '__main__':
    print('This is the a py_demo of bancroft algorithm')
    sats_pos, sats_clk = Simu.generate_sat_pos_clk(sat_num)
    rec_pos, rec_clk = Simu.generate_rec_pos_clk()
    obss = Simu.generate_obs(sats_pos, sats_clk, rec_pos, rec_clk)

    # observations corrected by sat clk
    obss_cor_satclk = []
    for i in range(sat_num):
        obss_cor_satclk.append(obss[i] + sats_clk[i])

    # judge the visibility of the sat
    sats_pos_visible = []
    sats_clk_visible = []
    obss_cor_satclk_visible = []
    visible = []
    for i in range(len(sats_pos)):
        if Simu.judge_visible(rec_pos, sats_pos[i]):
            sats_pos_visible.append(sats_pos[i])
            sats_clk_visible.append(sats_clk[i])
            obss_cor_satclk_visible.append(obss_cor_satclk[i])
            visible.append(1)
        else:
            visible.append(0)

    if ModeVisible:
        rec_pos_est, rec_clk_est, res = Bancroft.bancroft(sats_pos_visible, obss_cor_satclk_visible)
    else:
        rec_pos_est, rec_clk_est, res = Bancroft.bancroft(sats_pos, obss_cor_satclk)

    print('rec_pos_clk_true: ', rec_pos, rec_clk)
    print('rec_pos_clk_est: ', rec_pos_est, rec_clk_est)
    print('rec_pos_clk_accuracy: ', rec_pos_est - rec_pos, rec_clk_est - rec_clk)

    # Result Visualization
    fig = plt.figure()
    ax = fig.add_subplot(projection='3d')
    sat_pos_array = [[sats_pos[i][0] for i in range(sat_num)],
                     [sats_pos[i][1] for i in range(sat_num)],
                     [sats_pos[i][2] for i in range(sat_num)]]
    Earth = Simu.define_sphere([0, 0, 0], 6400 * 1e3)
    ax.plot(sat_pos_array[0], sat_pos_array[1], sat_pos_array[2],
            marker='.', linestyle='', label='sat', c='blue')
    ax.plot(Earth[0], Earth[1], Earth[2],
            alpha=0.5, label='Earth', c='green')

    ax.set_box_aspect([1, 1, 1])
    ax.set_xlim(-3 * 1e7, 3 * 1e7)
    ax.set_ylim(-3 * 1e7, 3 * 1e7)
    ax.set_zlim(-3 * 1e7, 3 * 1e7)

    ax.set_xlabel('X (m)')
    ax.set_ylabel('Y (m)')
    ax.set_zlabel('Z (m)')

    first_vis, first_invis = True, True
    for i in range(sat_num):
        if visible[i] == 1:
            if first_vis:
                ax.plot([rec_pos[0], sats_pos[i][0]], [rec_pos[1], sats_pos[i][1]],
                        [rec_pos[2], sats_pos[i][2]],
                        marker='', linestyle='-', c='black', label='vis')
                first_vis = False
            else:
                ax.plot([rec_pos[0], sats_pos[i][0]], [rec_pos[1], sats_pos[i][1]],
                        [rec_pos[2], sats_pos[i][2]],
                        marker='', linestyle='-', c='black')
        else:
            if first_invis:
                ax.plot([rec_pos[0], sats_pos[i][0]], [rec_pos[1], sats_pos[i][1]],
                        [rec_pos[2], sats_pos[i][2]],
                        marker='', linestyle='--', c='grey', label='invis')
                first_invis = False
            else:
                ax.plot([rec_pos[0], sats_pos[i][0]], [rec_pos[1], sats_pos[i][1]],
                        [rec_pos[2], sats_pos[i][2]],
                        marker='', linestyle='--', c='grey')

    ax.plot(rec_pos[0], rec_pos[1], rec_pos[2], marker='o', label='True', ms=6, c='orange')

    ax.plot(rec_pos_est[0], rec_pos_est[1], rec_pos_est[2], marker='*', label='Est', ms=4, c='red')

    ax.legend(ncol=2)

    plt.show()

