// homography_animate.jsfl

// Load the shared math file that sits next to this script
fl.outputPanel.clear();
fl.trace("scriptURI = " + fl.scriptURI);

var here = fl.scriptURI.substring(0, fl.scriptURI.lastIndexOf("/") + 1);
fl.trace("loading: " + here + "homography_math.js");
fl.runScript(here + "homography_math.js");

fl.trace("Homography is " + typeof Homography);

// Look through every layer's current frame for instances named p1 through p8
function findMarkers(tl) {
    var found = {};
    var frameIndex = tl.currentFrame;
    for (var i = 0; i < tl.layers.length; i++) {
        var frame = tl.layers[i].frames[frameIndex];
        if (!frame) continue;
        for (var j = 0; j < frame.elements.length; j++) {
            var el = frame.elements[j];
            if (el.elementType != "instance" || !el.libraryItem) {
                continue;
            }

            // If the item sits in a library folder its name looks like
            // "folder/p1", so keep only the part after the last slash.
            var parts = el.libraryItem.name.split("/");
            var name = parts[parts.length - 1];

            if (/^p[1-8]$/.test(name)) found[name] = el;
        }
    }
    return found;
}

function center(el) {
    return [el.left + el.width / 2, el.top + el.height / 2];
}

function main() {
    var dom = fl.getDocumentDOM();
    if (!dom) { alert("Open a document first."); return; }
    var tl = dom.getTimeline();

    // Gather the 8 marker points
    var markers = findMarkers(tl);
    var src = [], dst = [];
    for (var i = 1; i <= 4; i++) {
        var a = markers["p" + i], b = markers["p" + (i + 4)];
        if (!a || !b) {
            alert("Place 8 symbol instances named p1 ... p8 on the current frame.\n" +
                "p1-p4 are the source points, p5-p8 are the destination points.");
            return;
        }
        src.push(center(a));
        dst.push(center(b));
    }

    // Build the homography
    var result = Homography.build(src, dst);
    if (!result.ok) { alert(result.error); return; }

    // Collect the selected raw vector shapes
    var shapes = [];
    for (var s = 0; s < dom.selection.length; s++) {
        var el = dom.selection[s];
        if (el.elementType != "shape") continue;
        if (el.isGroup || el.isDrawingObject) {
            alert("Double-click into the group / drawing object first, then select the shapes inside.");
            return;
        }
        shapes.push(el);
    }
    if (shapes.length == 0) { alert("Select the vector shape(s) to distort"); return; }

    // Compute all the new positions first, then move things. Reading and writing at the same
    // time would read already-moved geometry.
    for (var s = 0; s < shapes.length; s++) {
        var shape = shapes[s];

        var newVerts = [];
        for (var v = 0; v < shape.vertices.length; v++) {
            var vert = shape.vertices[v];
            var p = result.map(vert.x, vert.y);
            if (!p) { alert("A point maps past the horizon. Try less extreme target points"); return; }
            newVerts.push(p);
        }

        // { edge, x, y } for curved edges
        var newControls = [];
        for (var e = 0; e < shape.edges.length; e++) {
            var edge = shape.edges[e];
            // Straight edges only need their endpoints
            if (edge.isLine) continue;
            var c = edge.getControl(1);
            var q = result.map(c.x, c.y);
            if (!q) { alert("A curve maps past the horizon. Try less extreme target points."); return; }
            newControls.push({ edge: edge, x: q[0], y: q[1] });
        }

        // Apply: vertices first, then curve control points
        shape.beginEdit();
        for (var v = 0; v < shape.vertices.length; v++) {
            shape.vertices[v].setLocation(newVerts[v][0], newVerts[v][1]);
        }
        for (var k = 0; k < newControls.length; k++) {
            newControls[k].edge.setControl(1, newControls[k].x, newControls[k].y);
        }
        shape.endEdit();
    }
}

try {
    main();
    fl.trace("Finished without errors");
} catch (err) {
    fl.trace("ERROR: " + err);
    if (err.lineNumber) fl.trace("line: " + err.lineNumber);
    if (err.stack) fl.trace(err.stack);
    alert("Error: " + err);
}