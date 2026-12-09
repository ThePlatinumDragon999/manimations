// homography_math.js
// Shared math for both the Photoshop and Animate scripts.
// Public API: Homography.build(src, dst)
//  src, dst: arrays of 4 points, each point is [x, y]
//  returns: { ok: false, error: "message"}
//       or: { ok: true, map: function (x, y) {...} }
// map(x, y) returns [newX, newY], or null if the point lands "behind the horizon".

var Homography = (function() {

    // Find the center of the points and a scale factor so the points sit
    // around the origin at an average distance of sqrt(2). Solving the equations
    // in this "normalized" space is much more numerically stable.
    function makeNorm(pts) {
        var n = pts.length;
        var cx = 0, cy = 0;
        for (var i = 0; i < n; i++) {
            cx += pts[i][0];
            cy += pts[i][1];
        }
        cx /= n;
        cy /= n;

        var d = 0;
        for (var i = 0; i < n; i++) {
            var dx = pts[i][0] - cx
            var dy = pts[i][1] - cy;
            // Distance from the center
            d += Math.sqrt(dx * dx + dy * dy);
        }
        d /= n;

        // All the points are in one spot
        if (d < 1e-9)
            return null;

        return { cx: cx, cy: cy, s: Math.SQRT2 / d}
    }

    // Pixels become normalized
    function toNorm(nm, p) {
        return [(p[0] - nm.cx) * nm.s, (p[1] - nm.cy) * nm.s];
    }

    // Normalized to pixels (reverse of above function)
    function fromNorm(nm, p) {
        return [p[0] / nm.s + nm.cx, p[1] / nm.s + nm.cy];
    }

    // Solve for the 8 homography parameters (h33 fixd at 1)
    // so that each src[i] maps to dst[i]. Returns null if degenerate.
    function solveHomography(src, dst) {
        var A = [];
        for (var i = 0; i < 4; i++) {
            var x = src[i][0], y = src[i][1];
            var u = dst[i][0], v = dst[i][1];
            A.push([x, y, 1, 0, 0, 0, -u * x, -u * y, u]);
            A.push([0, 0, 0, x, y, 1, -v * x, -v * y, v]);
        }

        // Gaussian elimination with partial pivoting
        for (var c = 0; c < 8; c++) {
            var p = c;
            for (var r = c + 1; r < 8; r++)
                if (Math.abs(A[r][c]) > Math.abs(A[p][c])) p = r;
            // degenerate points
            if (Math.abs(A[p][c]) < 1e-12) return null;
            var t = A[c]; A[c] = A[p]; A[p] = t;
            for (var r = 0; r < 8; r++) {
                if (r == c) continue;
                var f = A[r][c] / A[c][c];
                for (var k = c; k < 9; k++) A[r][k] -= f * A[c][k];
            }
        }
        var h = [];
        for (var i = 0; i < 8; i++) h.push(A[i][8] / A[i][i]);
        return h;
    }

    function wAt(h, x, y) {
        return h[6] * x + h[7] * y + 1;
    }

    function build(src, dst) {
        // Compute the shift/scale for each point set
        var ns = makeNorm(src);
        var nd = makeNorm(dst);
        if (!ns || !nd) return { ok: false, error: "Your points are degenerate (all in one spot)." };

        // Convert the points to normalized coordinates
        var srcN = [], dstN = [];
        for (var i = 0; i < 4; i++) {
            srcN.push(toNorm(ns, src[i]));
            dstN.push(toNorm(nd, dst[i]));
        }

        // Solve in normalized space
        var h = solveHomography(srcN, dstN);
        if (!h) { 
            return { ok: false, error: "Those points are degenerate (e.g. 3 in a line)."};
        }

        var sign = 0;
        for (var i = 0; i < 4; i++) {
            var w = wAt(h, srcN[i][0], srcN[i][1]);
            if (i === 0) sign = (w >= 0) ? 1 : -1;
            else if (w * sign <= 0) {
                return { ok: false, 
                    error: "Your points are in a bowtie order. Place 1-4 and 5-8 going around the shape in the same direction." };
            }
        }

        function map(x, y) {
            var p = toNorm(ns, [x, y]);
            var w = wAt(h, p[0], p[1]);
            // corner would land "behind" the vanishing line
            if (w * sign <= 1e-9) return null;
            var q = [(h[0] * p[0] + h[1] * p[1] + h[2]) / w,
                    (h[3] * p[0] + h[4] * p[1] + h[5]) / w];
            return fromNorm(nd, q);
        }

        return { ok: true, map: map};
    }

    return { build: build};
})();