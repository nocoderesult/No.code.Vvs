"""O singură dată, după decupare: chifla de sus e convexă, deci masca primește conturul întins de sus și semințele care ies din el."""
import cv2, numpy as np
import baza as B


def main():
    A, M = B.film("turn"), np.load(f"{B.LUCRU}/turn_m.npy", mmap_mode="r"); o = np.lib.format.open_memmap(f"{B.LUCRU}/turn_c.npy", "w+", np.uint8, M.shape); h, w = M.shape[1:]; y = np.arange(h)[:, None]
    for k in range(len(M)):
        m = (np.array(M[k]) > 128).astype(np.uint8); c, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(c, key=cv2.contourArea); s = np.zeros_like(m); cv2.fillPoly(s, [cv2.convexHull(c)], 1, cv2.LINE_8); lat = m.sum(1); ym = int(np.argmax(cv2.GaussianBlur(lat.astype(np.float32)[:, None], (0, 0), 9))); m = np.where(y < ym + 20, np.maximum(s, m), m).astype(np.uint8)
        im = np.array(A[k]); jur = cv2.dilate(m, np.ones((41, 25), np.uint8)); sem = ((cv2.GaussianBlur(im.max(2).astype(np.float32), (0, 0), 1.0) > 78) & (jur > 0) & (y < ym - 120)).astype(np.uint8); n, et = cv2.connectedComponents(np.maximum(sem, m)); m = np.where(et == et[int(0.7 * ym + 0.3 * (np.flatnonzero(m.any(1))[0])), int(np.flatnonzero(m[ym]).mean())], 1, 0).astype(np.uint8)
        o[k] = np.clip((cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.7) - 0.55) * 2.6 * 255 + 128, 0, 255).astype(np.uint8)
    o.flush(); print("chifla", o.shape); margine(A)


def margine(A):
    """marginea din dreapta a cărnii, sub chiflă, pe fiecare cadru: dincolo de ea e masa"""
    x = []
    for k in range(len(A)): r = cv2.GaussianBlur(np.array(A[k][1112:1140]).max(2).astype(np.float32).mean(0)[None], (0, 0), 3)[0]; masa = np.median(r[1080:1150]); x.append(np.flatnonzero(r[850:1080] < 0.62 * masa)[-1] + 850)
    x = np.array(x, np.float32); x = np.array([np.median(x[max(0, k - 7):k + 8]) for k in range(len(x))], np.float32); x = cv2.GaussianBlur(x[None], (0, 0), 5, borderType=cv2.BORDER_REPLICATE)[0]; np.save(f"{B.LUCRU}/turn_x.npy", x); print("margine", x[::20].round())


if __name__ == "__main__":
    main()
