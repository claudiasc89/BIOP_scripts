// ============================================================
//  FRC_two_channels.ijm
//  Generic version of a recorded "Duplicate + FRC Calculation" macro.
//  Pick the two channels, the Z slice (and frame) of the ACTIVE image,
//  duplicate those single planes and feed them to "FRC Calculation...".
// ============================================================

if (nImages == 0) exit("Please open an image first.");

origID    = getImageID();
origTitle = getTitle();
getDimensions(width, height, channels, slices, frames);
Stack.getPosition(curC, curZ, curT);     // use current position as default

criteria = newArray("Fixed 1/7", "Half-bit", "Three sigma");

// ---------------- dialog ----------------
Dialog.create("FRC between two channels");
Dialog.addMessage("Image: " + origTitle + "\n" +
                  "C = " + channels + "   Z = " + slices + "   T = " + frames);
Dialog.addNumber("Channel 1:", 1);
Dialog.addNumber("Channel 2:", minOf(2, channels));
Dialog.addNumber("Z slice:", curZ);
Dialog.addNumber("Frame:", curT);
Dialog.addChoice("Resolution criterion:", criteria, "Half-bit");
Dialog.addCheckbox("Display FRC curve", true);
Dialog.addCheckbox("Process ALL Z slices (loop)", false);
Dialog.addCheckbox("Close duplicated planes afterwards", true);
Dialog.show();

c1        = Dialog.getNumber();
c2        = Dialog.getNumber();
zSel      = Dialog.getNumber();
tSel      = Dialog.getNumber();
crit      = Dialog.getChoice();
showCurve = Dialog.getCheckbox();
allZ      = Dialog.getCheckbox();
closeDup  = Dialog.getCheckbox();

// ---------------- sanity checks ----------------
if (channels < 2) exit("This macro needs an image with at least 2 channels.");
c1   = clampVal(c1,   1, channels);
c2   = clampVal(c2,   1, channels);
zSel = clampVal(zSel, 1, slices);
tSel = clampVal(tSel, 1, frames);
if (c1 == c2) exit("Channel 1 and Channel 2 must be different.");

// ---------------- run ----------------
setBatchMode(false);   // the FRC plugin creates plots/windows

if (allZ) {
    for (z = 1; z <= slices; z++)
        doFRC(origID, c1, c2, z, tSel, crit, showCurve, closeDup);
} else {
    doFRC(origID, c1, c2, zSel, tSel, crit, showCurve, closeDup);
}

selectImage(origID);
print("Done.");

// ============================================================
//                        FUNCTIONS
// ============================================================

function doFRC(id, ch1, ch2, z, t, crit, showCurve, closeDup) {
    // unique, bracket-safe titles
    t1 = "FRC_C" + ch1 + "_Z" + z + "_T" + t;
    t2 = "FRC_C" + ch2 + "_Z" + z + "_T" + t;

    dupPlane(id, ch1, z, t, t1);
    dupPlane(id, ch2, z, t, t2);

    args = "image_1=[" + t1 + "] image_2=[" + t2 + "] resolution=[" + crit + "]";
    if (showCurve) args = args + " display";
    print("FRC  ->  C" + ch1 + " vs C" + ch2 + "   Z=" + z + "  T=" + t);
    run("FRC Calculation...", args);

    if (closeDup) {
        if (isOpen(t1)) { selectWindow(t1); close(); }
        if (isOpen(t2)) { selectWindow(t2); close(); }
    }
}

// duplicate ONE plane (c,z,t) of the image with the given ID
function dupPlane(id, c, z, t, newTitle) {
    selectImage(id);
    if (isOpen(newTitle)) { selectWindow(newTitle); close(); selectImage(id); }
    opt = "title=[" + newTitle + "]";
    if (nSlices > 1) {
        opt = opt + " duplicate";
        getDimensions(w, h, cc, zz, tt);
        if (cc > 1) opt = opt + " channels=" + c;
        if (zz > 1) opt = opt + " slices="   + z;
        if (tt > 1) opt = opt + " frames="   + t;
    }
    run("Duplicate...", opt);
    rename(newTitle);          // make sure the title is exactly what we expect
}

function clampVal(v, lo, hi) {
    v = round(v);
    if (v < lo) v = lo;
    if (v > hi) v = hi;
    return v;
}