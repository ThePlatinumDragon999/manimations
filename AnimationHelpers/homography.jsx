// Photoshop script that allows for an image distort effect with interior points rather than the corners.
// To use it, place four color samplers on your original image (labled 1-4). Then place four more color samplers (5-8).
// Then when you run this script, the image will take point 1 and move it to point 5, point 2 and move it to point 6, 
// and so on, distorting the image.

// Mathematically speaking, this is known as a homography. The code computes the 8 parameters for the homography that maps
// points 1-4 to points 5-8, then uses that homography to move the corner points of the active layer (using Photoshop's distort tool).

//@target photoshop

var oldUnits = app.preferences.rulerUnits;
app.preferences.rulerUnits = Units.PIXELS;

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

// Solve for H (8 unknowns, h33 = 1) mapping each src[i] -> dst[i]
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

function applyH(h, x, y, sign) {
    var w = wAt(h, x, y);
    // corner would land "behind" the vanishing line
    if (w * sign <= 1e-9) return null;
    return [(h[0] * x + h[1] * y + h[2]) / w,
            (h[3] * x + h[4] * y + h[5]) / w];
}

// Shamelessly stolen from the Photoshop forums
function non_affine_transform(p0, p1) 
    {  
    try {
        var d = new ActionDescriptor();
        var r = new ActionReference();
        r.putEnumerated(stringIDToTypeID("layer"), stringIDToTypeID("ordinal"), stringIDToTypeID("targetEnum"));
        d.putReference(stringIDToTypeID("null"), r);
        var l = new ActionList();
        l.putUnitDouble(stringIDToTypeID("pixelsUnit"), p0[0]);
        l.putUnitDouble(stringIDToTypeID("pixelsUnit"), p0[1]);
        l.putUnitDouble(stringIDToTypeID("pixelsUnit"), p0[2]);
        l.putUnitDouble(stringIDToTypeID("pixelsUnit"), p0[3]);
        d.putList(stringIDToTypeID("rectangle"), l );
        var l = new ActionList();
        l.putUnitDouble(stringIDToTypeID("pixelsUnit"), p1[0][0]);
        l.putUnitDouble(stringIDToTypeID("pixelsUnit"), p1[0][1]);
        l.putUnitDouble(stringIDToTypeID("pixelsUnit"), p1[1][0]);
        l.putUnitDouble(stringIDToTypeID("pixelsUnit"), p1[1][1]);
        l.putUnitDouble(stringIDToTypeID("pixelsUnit"), p1[2][0]);
        l.putUnitDouble(stringIDToTypeID("pixelsUnit"), p1[2][1]);
        l.putUnitDouble(stringIDToTypeID("pixelsUnit"), p1[3][0]);
        l.putUnitDouble(stringIDToTypeID("pixelsUnit"), p1[3][1]);
        d.putList(stringIDToTypeID("quadrilateral"), l);
        d.putEnumerated(stringIDToTypeID("interpolation"), stringIDToTypeID("interpolationType"), stringIDToTypeID("bicubic"));
        executeAction(stringIDToTypeID("transform"), d, DialogModes.NO); 
    
        return true;
        }
    catch (e) { alert(e); return false; }        
    }

function main() {
    var doc = app.activeDocument;
    var layer = doc.activeLayer;
    var cs = doc.colorSamplers;

    if (cs.length < 8) {
        alert("Place 8 Color Samplers: 1-4 source points, 5-8 = destination points.")
        app.preferences.rulerUnits = oldUnits;
        return;
    }

    var src = [], dst = [];
    for (var i = 0; i < 4; i++) {
        src.push([cs[i].position[0].as("px"),     cs[i].position[1].as("px")]);
        dst.push([cs[i + 4].position[0].as("px"), cs[i + 4].position[1].as("px")]);
    }

    // Compute the shift/scale for each point set
    var ns = makeNorm(src);
    var nd = makeNorm(dst);
    if (!ns || !nd) { alter("Your points are degenerate (all in one spot)."); return; }

    // Convert the points to normalized coordinates
    var srcN = [], dstN = [];
    for (var i = 0; i < 4; i++) {
        srcN.push(toNorm(ns, src[i]));
        dstN.push(toNorm(nd, dst[i]));
    }

    // Solve in normalized space
    var h = solveHomography(srcN, dstN);
    if (!h) { 
        alert("Those points are degenerate (e.g. 3 in a line)."); 
        app.preferences.rulerUnits = oldUnits;
        return;
    }

    var sign = 0;
    for (var i = 0; i < 4; i++) {
        var w = wAt(h, srcN[i][0], srcN[i][1]);
        if (i === 0) sign = (w >= 0) ? 1 : -1;
        else if (w * sign <= 0) {
            alert("Your points are in a bowtie order. Place 1-4 and 5-8 going around the shape in the same direction");
            app.preferences.rulerUnits = oldUnits;
            return;
        }
    }

    // Layer bounds corners in order; TL, TR, BR, BL
    var b = layer.bounds;
    var L = b[0].as("px"), T = b[1].as("px"), R = b[2].as("px"), B = b[3].as("px");
    var corners = [[L, T], [R, T], [R, B], [L, B]];

    var newCorners = [];
    for (var i = 0; i < 4; i++) {
        var cN = toNorm(ns, corners[i]);
        var pN = applyH(h, cN[0], cN[1], sign);
        if (!pN) { 
            alert("A corner maps past the horizon. Try less extreme target points."); 
            app.preferences.rulerUnits = oldUnits;
            return; 
        }
        newCorners.push(fromNorm(nd, pN));
    }

    non_affine_transform([L, T, R, B], newCorners);

    app.preferences.rulerUnits = oldUnits;
}

app.activeDocument.suspendHistory("Homography from 4 points", "main()");