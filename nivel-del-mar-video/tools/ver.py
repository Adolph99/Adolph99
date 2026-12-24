"""vista rápida de las capas de una zona"""
import sys, numpy as np, cv2; n = sys.argv[1]; C = "cache/"; k = int(sys.argv[2]); c = np.load(C + n + "_c.npy", mmap_mode="r")[::k, ::k].astype(np.float32); F = np.load(C + n + "_F.npy", mmap_mode="r")[::k, ::k]; h = np.load(C + n + "_h2.npy", mmap_mode="r")[::k, ::k]; a = np.load(C + n + "_agua.npy", mmap_mode="r")[::k, ::k, None] / 255.; sal = []
for L in map(float, sys.argv[3:]):
    W = np.where(F < 0, np.maximum(L, F), np.where(L > F, L, -9999)); d = W - h; k_ = c[..., :3] * c[..., 3:] / 128; k_ = k_ * (1 - a) + np.array([15, 50, 74]) * a; w = np.exp(-np.maximum(d, 0) / 900.)[..., None] * np.array([22, 66, 92]); sal.append(np.where((d > 0)[..., None], w + 4, k_))
cv2.imwrite(sys.argv[2] + n + ".jpg" if 0 else f"out/{n}.jpg", np.clip(np.hstack(sal), 0, 255)[..., ::-1]); print(sal[0].shape)
