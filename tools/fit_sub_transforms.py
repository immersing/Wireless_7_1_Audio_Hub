import numpy as np

# Sub 1 points:
p1_j5 = np.array([4526.54, -5504.09])
p1_j6 = np.array([4526.54, -5425.35])
p1_u_first = np.array([2505.79, -5949.34]) # U3
p1_u_second = np.array([3805.79, -5949.34]) # U4

subs = {
    2: {
        'j5': np.array([5503.45, -2472.79]),
        'j6': np.array([5424.71, -2472.79]),
        'u_first': np.array([5948.69, -4498.54]), # U6 (Farther)
        'u_second': np.array([5948.69, -3198.54]), # U5 (Closer)
    },
    3: {
        'j5': np.array([1496.16, -4686.14]),
        'j6': np.array([1574.90, -4686.14]),
        'u_first': np.array([1045.91, -2507.91]), # U7
        'u_second': np.array([1045.91, -3807.91]), # U8
    },
    4: {
        'j5': np.array([2318.42, -1494.60]),
        'j6': np.array([2318.42, -1573.34]),
        'u_first': np.array([3196.65, -1049.36]), # U9
        'u_second': np.array([4496.65, -1049.36]), # U10
    }
}



for s_num, pts in subs.items():
    print(f"\n=== SUB {s_num} TRANSFORMATION FIT ===")
    src = np.array([p1_j5, p1_j6, p1_u_first, p1_u_second])
    dst = np.array([pts['j5'], pts['j6'], pts['u_first'], pts['u_second']])
    
    # Try 4 standard orthogonal rotation matrices: R(0), R(90), R(180), R(270)
    # and reflections if any
    best_err = 999999
    best_op = None
    for deg in [0, 90, 180, 270]:
        rad = np.radians(deg)
        c, s = np.cos(rad), np.sin(rad)
        for mirror_x in [1, -1]:
            for mirror_y in [1, -1]:
                M = np.array([[c * mirror_x, -s * mirror_y],
                              [s * mirror_x,  c * mirror_y]])
                # translation = dst_mean - M * src_mean
                trans = dst.mean(axis=0) - (src @ M.T).mean(axis=0)
                pred = src @ M.T + trans
                err = np.max(np.linalg.norm(pred - dst, axis=1))
                if err < best_err:
                    best_err = err
                    best_op = (deg, mirror_x, mirror_y, M, trans)
                    
    deg, mx, my, M, trans = best_op
    print(f"Best fit: deg={deg}, mirror=({mx}, {my}), max error = {best_err:.2f} mil")
    print(f"M =\n{M}")
    print(f"trans = {trans}")
    for i in range(4):
        p_act = dst[i]
        p_pred = src[i] @ M.T + trans
        print(f"  pt {i}: actual=({p_act[0]:.2f}, {p_act[1]:.2f}) pred=({p_pred[0]:.2f}, {p_pred[1]:.2f}) diff={np.linalg.norm(p_pred - p_act):.2f} mil")
