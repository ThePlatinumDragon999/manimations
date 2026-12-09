// Photoshop script that allows for an image distort effect with interior points rather than the corners.
// To use it, place four color samplers on your original image (labled 1-4). Then place four more color samplers (5-8).
// Then when you run this script, the image will take point 1 and move it to point 5, point 2 and move it to point 6, 
// and so on, distorting the image.

// Mathematically speaking, this is known as a homography. The code computes the 8 parameters for the homography that maps
// points 1-4 to points 5-8, then uses that homography to move the corner points of the active layer (using Photoshop's distort tool).

// homography_photoshop.jsx
//@target photoshop
//@include "homography_math.js"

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
        return;
    }

    // Read the samplers into plain [x, y] arrays
    var src = [], dst = [];
    for (var i = 0; i < 4; i++) {
        src.push([cs[i].position[0].as("px"),     cs[i].position[1].as("px")]);
        dst.push([cs[i + 4].position[0].as("px"), cs[i + 4].position[1].as("px")]);
    }

    var result = Homography.build(src, dst);
    if (!result.ok) { alert(result.error); return;}

    // Layer bounds corners in order; TL, TR, BR, BL
    var b = layer.bounds;
    var L = b[0].as("px"), T = b[1].as("px"), R = b[2].as("px"), B = b[3].as("px");
    var corners = [[L, T], [R, T], [R, B], [L, B]];

    var newCorners = [];
    for (var i = 0; i < 4; i++) {
        var p = result.map(corners[i][0], corners[i][1]);
        if (!p) { 
            alert("A corner maps past the horizon. Try less extreme target points."); 
            return; 
        }
        newCorners.push(p);
    }

    non_affine_transform([L, T, R, B], newCorners);
}

var oldUnits = app.preferences.rulerUnits;
app.preferences.rulerUnits = Units.PIXELS;
try {
    app.activeDocument.suspendHistory("Homography from 4 points", "main()");
} finally {
    app.preferences.rulerUnits = oldUnits;
}