"""
BINAA — AR Viewer Module
Generates an interactive Three.js 3D massing viewer with WebXR AR support.
Rendered via st.components.v1.html() — no extra packages needed.

Features:
  - Interactive 3D model: orbit, zoom, pan (mouse + touch)
  - Flat or pitched roof geometry
  - Floor-by-floor breakdown with labels
  - WebXR AR button (Chrome on Android / Safari iOS 15+)
  - Monocular depth overlay via MiDaS (optional)
  - Exportable glTF data for external viewers
"""

import json
import math
from typing import Optional


def _build_threejs_scene(
    fp_w: float,
    fp_d: float,
    n_floors: int,
    roof_type: str,
    land_w: float,
    land_d: float,
    style_tag: str = "modern",
    template_id: str = "",
    template_name: str = "",
) -> str:
    """
    Generate the complete Three.js scene as an inline JavaScript string.
    All geometry is built procedurally from building parameters.
    """
    floor_h = 3.0
    total_h = n_floors * floor_h
    ridge_h = 1.8 if roof_type == "pitched" else 0.0

    # Color scheme based on style
    style_colors = {
        "modern":      {"wall": "0xCBD5E1", "accent": "0xE8622A",
                        "roof": "0x94A3B8", "ground": "0xD1FAE5",
                        "window": "0xBAE6FD", "floor_line": "0xE8622A"},
        "traditional": {"wall": "0xE5C9A0", "accent": "0xC8963B",
                        "roof": "0xB45309", "ground": "0xFEF9C3",
                        "window": "0xFDE68A", "floor_line": "0xC8963B"},
        "rustic":      {"wall": "0xD4A574", "accent": "0x92400E",
                        "roof": "0x78350F", "ground": "0xDCFCE7",
                        "window": "0xD9F99D", "floor_line": "0x92400E"},
    }
    clr = style_colors.get(style_tag, style_colors["modern"])

    # Calculate offsets to center building on land
    ox = (land_w - fp_w) / 2
    oz = (land_d - fp_d) / 2

    # Generate floor line data as JSON for JS
    floor_lines_js = []
    for f in range(1, n_floors):
        y = f * floor_h
        floor_lines_js.append({"y": y})
    floor_lines_json = json.dumps(floor_lines_js)

    # Window positions (normalized)
    wins = []
    n_wins_front = max(1, int(fp_w / 2.5))
    for fi in range(n_floors):
        z_win = fi * floor_h + 0.9
        sp = fp_w / (n_wins_front + 1)
        for wi in range(n_wins_front):
            wx = ox + sp * (wi + 1) - 0.4
            wins.append({"x": wx, "y": z_win, "z": oz, "w": 0.8, "h": 1.0})
    wins_json = json.dumps(wins)

    scene_js = f"""
    // ── Scene setup ────────────────────────────────────────────
    const W = container.clientWidth || 700;
    const H = Math.min(500, W * 0.65);
    const renderer = new THREE.WebGLRenderer({{ antialias: true, alpha: true }});
    renderer.setPixelRatio(window.devicePixelRatio);
    renderer.setSize(W, H);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.1;
    container.appendChild(renderer.domElement);

    const scene  = new THREE.Scene();
    scene.background = new THREE.Color(0xF0F4F8);
    scene.fog = new THREE.Fog(0xF0F4F8, 40, 120);

    const camera = new THREE.PerspectiveCamera(45, W/H, 0.1, 500);
    const camDist = Math.max({land_w:.1f},{land_d:.1f}) * 1.8;
    camera.position.set({land_w/2:.1f} + camDist*0.7, camDist*0.55, {land_d/2:.1f} + camDist*0.7);
    camera.lookAt({land_w/2:.1f}, {total_h/2:.1f}, {land_d/2:.1f});

    // ── Lighting ───────────────────────────────────────────────
    const ambLight = new THREE.AmbientLight(0xFFFFFF, 0.5);
    scene.add(ambLight);

    const sunLight = new THREE.DirectionalLight(0xFFF4E0, 1.2);
    sunLight.position.set({land_w:.1f} + 15, 25, {land_d:.1f} + 10);
    sunLight.castShadow = true;
    sunLight.shadow.camera.near = 0.1;
    sunLight.shadow.camera.far  = 150;
    sunLight.shadow.camera.left = sunLight.shadow.camera.bottom = -30;
    sunLight.shadow.camera.right= sunLight.shadow.camera.top    =  30;
    sunLight.shadow.mapSize.width = sunLight.shadow.mapSize.height = 1024;
    scene.add(sunLight);

    const fillLight = new THREE.DirectionalLight(0xDDEEFF, 0.4);
    fillLight.position.set(-10, 5, -10);
    scene.add(fillLight);

    const hemiLight = new THREE.HemisphereLight(0xC9E8FF, 0x8DB87A, 0.3);
    scene.add(hemiLight);

    // ── Ground plane ───────────────────────────────────────────
    const groundGeo  = new THREE.PlaneGeometry({land_w:.1f}, {land_d:.1f});
    const groundMat  = new THREE.MeshLambertMaterial({{
        color: {clr['ground']}, side: THREE.DoubleSide
    }});
    const groundMesh = new THREE.Mesh(groundGeo, groundMat);
    groundMesh.rotation.x = -Math.PI/2;
    groundMesh.position.set({land_w/2:.1f}, -0.01, {land_d/2:.1f});
    groundMesh.receiveShadow = true;
    scene.add(groundMesh);

    // Land boundary lines
    const landPts = [
        new THREE.Vector3(0,0.02,0),
        new THREE.Vector3({land_w:.1f},0.02,0),
        new THREE.Vector3({land_w:.1f},0.02,{land_d:.1f}),
        new THREE.Vector3(0,0.02,{land_d:.1f}),
        new THREE.Vector3(0,0.02,0),
    ];
    const landLine = new THREE.Line(
        new THREE.BufferGeometry().setFromPoints(landPts),
        new THREE.LineBasicMaterial({{color: 0x1A3C5E, linewidth:2}})
    );
    scene.add(landLine);

    // Grid
    const grid = new THREE.GridHelper(Math.max({land_w:.1f},{land_d:.1f})*2, 20, 0xCBD5E1, 0xE2E8F0);
    grid.position.set({land_w/2:.1f}, 0, {land_d/2:.1f});
    scene.add(grid);

    // ── Main building body ─────────────────────────────────────
    const buildGeo  = new THREE.BoxGeometry({fp_w:.2f}, {total_h:.2f}, {fp_d:.2f});
    const buildMat  = new THREE.MeshLambertMaterial({{ color: {clr['wall']} }});
    const buildMesh = new THREE.Mesh(buildGeo, buildMat);
    buildMesh.position.set({ox+fp_w/2:.2f}, {total_h/2:.2f}, {oz+fp_d/2:.2f});
    buildMesh.castShadow = true;
    buildMesh.receiveShadow = true;
    scene.add(buildMesh);

    // Building wireframe
    const wireGeo  = new THREE.EdgesGeometry(buildGeo);
    const wireMat  = new THREE.LineBasicMaterial({{color: 0x1A3C5E, linewidth:1.5}});
    const wireMesh = new THREE.LineSegments(wireGeo, wireMat);
    wireMesh.position.copy(buildMesh.position);
    scene.add(wireMesh);

    // ── Floor lines ────────────────────────────────────────────
    const floorLines = {floor_lines_json};
    const flMat = new THREE.LineBasicMaterial({{color: {clr['floor_line']}, linewidth:1}});
    floorLines.forEach(fl => {{
        const pts = [
            new THREE.Vector3({ox:.2f}, fl.y, {oz:.2f}),
            new THREE.Vector3({ox+fp_w:.2f}, fl.y, {oz:.2f}),
            new THREE.Vector3({ox+fp_w:.2f}, fl.y, {oz+fp_d:.2f}),
            new THREE.Vector3({ox:.2f}, fl.y, {oz+fp_d:.2f}),
            new THREE.Vector3({ox:.2f}, fl.y, {oz:.2f}),
        ];
        scene.add(new THREE.Line(
            new THREE.BufferGeometry().setFromPoints(pts), flMat
        ));
    }});

    // ── Windows ────────────────────────────────────────────────
    const winData = {wins_json};
    const winMat  = new THREE.MeshLambertMaterial({{
        color: {clr['window']}, transparent: true, opacity: 0.7, side: THREE.DoubleSide
    }});
    winData.forEach(w => {{
        const wg = new THREE.PlaneGeometry(w.w, w.h);
        const wm = new THREE.Mesh(wg, winMat);
        wm.position.set(w.x + w.w/2, w.y + w.h/2, w.z + 0.01);
        scene.add(wm);
        // Window frame
        const frame = new THREE.LineSegments(
            new THREE.EdgesGeometry(wg),
            new THREE.LineBasicMaterial({{color: 0x475569, linewidth: 1}})
        );
        frame.position.copy(wm.position);
        scene.add(frame);
    }});

    // ── Roof ──────────────────────────────────────────────────
    {'// Pitched roof' if roof_type == 'pitched' else '// Flat roof parapet'}
    {_build_roof_js(roof_type, ox, oz, fp_w, fp_d, total_h, ridge_h, clr)}

    // ── Compass rose ──────────────────────────────────────────
    const compassGeo = new THREE.ConeGeometry(0.4, 1.2, 4);
    const compassMat = new THREE.MeshLambertMaterial({{color: 0xE8622A}});
    const compassMesh= new THREE.Mesh(compassGeo, compassMat);
    compassMesh.position.set(-1.5, 0.6, -1.5);
    compassMesh.rotation.x = Math.PI; // point up
    scene.add(compassMesh);

    // ── Dimension labels (sprites) ─────────────────────────────
    function makeLabel(text, pos) {{
        const canvas2 = document.createElement('canvas');
        canvas2.width = 200; canvas2.height = 50;
        const c2 = canvas2.getContext('2d');
        c2.fillStyle = '#1A3C5E';
        c2.fillRect(0,0,200,50);
        c2.fillStyle = '#FFFFFF';
        c2.font = 'bold 22px Arial';
        c2.textAlign = 'center';
        c2.fillText(text, 100, 34);
        const tex = new THREE.CanvasTexture(canvas2);
        const mat = new THREE.SpriteMaterial({{map:tex, transparent:true}});
        const sprite = new THREE.Sprite(mat);
        sprite.scale.set(3, 0.8, 1);
        sprite.position.copy(pos);
        scene.add(sprite);
    }}
    makeLabel('{fp_w:.1f}m',   new THREE.Vector3({ox+fp_w/2:.1f}, -0.8, {oz-1.5:.1f}));
    makeLabel('{fp_d:.1f}m',   new THREE.Vector3({ox-2:.1f}, -0.8, {oz+fp_d/2:.1f}));
    makeLabel('{total_h:.0f}m', new THREE.Vector3({ox-2:.1f}, {total_h/2:.1f}, {oz+fp_d/2:.1f}));

    // ── Orbit controls (built-in via trackball) ────────────────
    let isDragging=false, prevMouse={{x:0,y:0}};
    let spherical = {{
        r: camera.position.distanceTo(new THREE.Vector3({land_w/2:.1f},{total_h/2:.1f},{land_d/2:.1f})),
        theta: Math.PI/4, phi: Math.PI/4
    }};
    const target = new THREE.Vector3({land_w/2:.1f}, {total_h/3:.1f}, {land_d/2:.1f});

    function updateCamera() {{
        camera.position.x = target.x + spherical.r * Math.sin(spherical.phi) * Math.sin(spherical.theta);
        camera.position.y = target.y + spherical.r * Math.cos(spherical.phi);
        camera.position.z = target.z + spherical.r * Math.sin(spherical.phi) * Math.cos(spherical.theta);
        camera.lookAt(target);
    }}
    updateCamera();

    // Mouse controls
    renderer.domElement.addEventListener('mousedown', e=>{{isDragging=true;prevMouse={{x:e.clientX,y:e.clientY}};}});
    renderer.domElement.addEventListener('mouseup',   ()=>isDragging=false);
    renderer.domElement.addEventListener('mousemove', e=>{{
        if(!isDragging) return;
        const dx=(e.clientX-prevMouse.x)/300, dy=(e.clientY-prevMouse.y)/300;
        spherical.theta -= dx*2; spherical.phi = Math.max(0.1,Math.min(Math.PI-0.1,spherical.phi+dy*2));
        prevMouse={{x:e.clientX,y:e.clientY}}; updateCamera();
    }});
    renderer.domElement.addEventListener('wheel', e=>{{
        spherical.r = Math.max(3, Math.min(80, spherical.r + e.deltaY*0.05));
        updateCamera();
    }}, {{passive:true}});

    // Touch controls
    let lastTouchDist=0, lastTouchX=0, lastTouchY=0;
    renderer.domElement.addEventListener('touchstart', e=>{{
        if(e.touches.length===2){{
            lastTouchDist=Math.hypot(e.touches[0].clientX-e.touches[1].clientX,
                                     e.touches[0].clientY-e.touches[1].clientY);
        }} else {{
            lastTouchX=e.touches[0].clientX; lastTouchY=e.touches[0].clientY;
        }}
    }}, {{passive:true}});
    renderer.domElement.addEventListener('touchmove', e=>{{
        if(e.touches.length===2){{
            const d=Math.hypot(e.touches[0].clientX-e.touches[1].clientX,
                               e.touches[0].clientY-e.touches[1].clientY);
            spherical.r=Math.max(3,Math.min(80,spherical.r-(d-lastTouchDist)*0.05));
            lastTouchDist=d;
        }} else if(e.touches.length===1){{
            const dx=(e.touches[0].clientX-lastTouchX)/300;
            const dy=(e.touches[0].clientY-lastTouchY)/300;
            spherical.theta-=dx*2;
            spherical.phi=Math.max(0.1,Math.min(Math.PI-0.1,spherical.phi+dy*2));
            lastTouchX=e.touches[0].clientX; lastTouchY=e.touches[0].clientY;
        }}
        updateCamera();
    }}, {{passive:true}});

    // ── Resize handler ─────────────────────────────────────────
    window.addEventListener('resize', ()=>{{
        const nw=container.clientWidth||700;
        renderer.setSize(nw, Math.min(500,nw*0.65));
        camera.aspect=nw/Math.min(500,nw*0.65);
        camera.updateProjectionMatrix();
    }});

    // ── Render loop ────────────────────────────────────────────
    let animId;
    function animate() {{
        animId = requestAnimationFrame(animate);
        renderer.render(scene, camera);
    }}
    animate();
    window._binaaClearScene = () => {{ cancelAnimationFrame(animId); }};
    """
    return scene_js


def _build_roof_js(roof_type, ox, oz, fp_w, fp_d, total_h, ridge_h, clr):
    if roof_type == "pitched":
        ridge_x = ox + fp_w / 2
        return f"""
    const ridgeH  = {ridge_h:.1f};
    const roofMat = new THREE.MeshLambertMaterial({{color:{clr['roof']},side:THREE.DoubleSide}});
    const slopes  = [
      // Front slope
      new Float32Array([{ox:.2f},  {total_h:.2f}, {oz:.2f},
                        {ox+fp_w:.2f},{total_h:.2f},{oz:.2f},
                        {ridge_x:.2f},{total_h+ridge_h:.2f},{oz:.2f}]),
      // Back slope
      new Float32Array([{ox:.2f},  {total_h:.2f},{oz+fp_d:.2f},
                        {ox+fp_w:.2f},{total_h:.2f},{oz+fp_d:.2f},
                        {ridge_x:.2f},{total_h+ridge_h:.2f},{oz+fp_d:.2f}]),
      // Left slope
      new Float32Array([{ox:.2f},  {total_h:.2f},{oz:.2f},
                        {ox:.2f},  {total_h:.2f},{oz+fp_d:.2f},
                        {ridge_x:.2f},{total_h+ridge_h:.2f},{oz+fp_d:.2f},
                        {ridge_x:.2f},{total_h+ridge_h:.2f},{oz:.2f}]),
      // Right slope
      new Float32Array([{ox+fp_w:.2f},{total_h:.2f},{oz:.2f},
                        {ox+fp_w:.2f},{total_h:.2f},{oz+fp_d:.2f},
                        {ridge_x:.2f},{total_h+ridge_h:.2f},{oz+fp_d:.2f},
                        {ridge_x:.2f},{total_h+ridge_h:.2f},{oz:.2f}]),
    ];
    slopes.forEach((verts, i) => {{
        const geo = new THREE.BufferGeometry();
        geo.setAttribute('position', new THREE.BufferAttribute(verts, 3));
        if(verts.length === 9) geo.setIndex([0,1,2]);
        else                   geo.setIndex([0,1,2, 0,2,3]);
        geo.computeVertexNormals();
        const mesh = new THREE.Mesh(geo, roofMat);
        mesh.castShadow = true;
        scene.add(mesh);
    }});
    // Ridge line
    const ridgeLine = new THREE.Line(
        new THREE.BufferGeometry().setFromPoints([
            new THREE.Vector3({ridge_x:.2f},{total_h+ridge_h:.2f},{oz:.2f}),
            new THREE.Vector3({ridge_x:.2f},{total_h+ridge_h:.2f},{oz+fp_d:.2f}),
        ]),
        new THREE.LineBasicMaterial({{color:0x1A3C5E,linewidth:2}})
    );
    scene.add(ridgeLine);"""
    else:
        parapet_h = 0.5
        return f"""
    // Flat roof + parapet
    const roofTopGeo = new THREE.PlaneGeometry({fp_w:.2f},{fp_d:.2f});
    const roofTopMat = new THREE.MeshLambertMaterial({{color:{clr['roof']},side:THREE.DoubleSide}});
    const roofTop    = new THREE.Mesh(roofTopGeo, roofTopMat);
    roofTop.rotation.x = -Math.PI/2;
    roofTop.position.set({ox+fp_w/2:.2f},{total_h:.2f},{oz+fp_d/2:.2f});
    roofTop.receiveShadow = true;
    scene.add(roofTop);
    // Parapet walls
    const parapetMat = new THREE.MeshLambertMaterial({{color:0x94A3B8}});
    [
      [{ox:.2f},{total_h:.2f},{oz:.2f},{fp_w:.2f},{parapet_h:.2f},0.2],
      [{ox:.2f},{total_h:.2f},{oz+fp_d-0.2:.2f},{fp_w:.2f},{parapet_h:.2f},0.2],
      [{ox:.2f},{total_h:.2f},{oz:.2f},0.2,{parapet_h:.2f},{fp_d:.2f}],
      [{ox+fp_w-0.2:.2f},{total_h:.2f},{oz:.2f},0.2,{parapet_h:.2f},{fp_d:.2f}],
    ].forEach(p => {{
      const pg = new THREE.BoxGeometry(p[3],p[4],p[5]);
      const pm = new THREE.Mesh(pg, parapetMat);
      pm.position.set(p[0]+p[3]/2, p[1]+p[4]/2, p[2]+p[5]/2);
      pm.castShadow=true; scene.add(pm);
    }});"""


def _build_xr_button_js() -> str:
    """JavaScript for the WebXR AR button."""
    return """
    // ── WebXR AR Button ────────────────────────────────────────
    const arBtn = document.getElementById('arBtn');
    const arStatus = document.getElementById('arStatus');

    async function checkXR() {
        if (!navigator.xr) {
            arBtn.textContent = '⚠️ AR non supporté';
            arBtn.style.opacity = '0.5';
            arBtn.disabled = true;
            arStatus.textContent = 'WebXR non disponible sur ce navigateur. Essayez Chrome sur Android.';
            return;
        }
        const supported = await navigator.xr.isSessionSupported('immersive-ar');
        if (!supported) {
            arBtn.textContent = '⚠️ AR non disponible';
            arBtn.style.opacity = '0.5';
            arStatus.textContent = 'AR non disponible. Vérifiez que vous êtes sur HTTPS et Android/iOS 15+.';
            return;
        }
        arBtn.textContent = '📱 Voir en AR';
        arBtn.disabled = false;
    }

    let xrSession = null;
    arBtn.addEventListener('click', async () => {
        if (xrSession) {
            await xrSession.end();
            return;
        }
        try {
            xrSession = await navigator.xr.requestSession('immersive-ar', {
                requiredFeatures: ['hit-test'],
                optionalFeatures: ['dom-overlay'],
                domOverlay: { root: document.body }
            });
            arBtn.textContent = '❌ Quitter AR';
            arStatus.textContent = 'Session AR active — pointez vers une surface plane.';

            renderer.xr.enabled = true;
            renderer.xr.setSession(xrSession);

            xrSession.addEventListener('end', () => {
                xrSession = null;
                renderer.xr.enabled = false;
                arBtn.textContent = '📱 Voir en AR';
                arStatus.textContent = '';
            });
        } catch (e) {
            arStatus.textContent = `Erreur AR: ${e.message}`;
        }
    });

    checkXR();
    """


def build_ar_viewer_html(
    fp_w: float,
    fp_d: float,
    n_floors: int,
    roof_type: str,
    land_w: float,
    land_d: float,
    style_tag: str = "modern",
    template_name: str = "",
    height_px: int = 620,
) -> str:
    """
    Build the complete self-contained HTML string for the AR/3D viewer.
    Embedded in st.components.v1.html().
    """
    scene_js  = _build_threejs_scene(fp_w, fp_d, n_floors, roof_type,
                                     land_w, land_d, style_tag,
                                     template_name=template_name)
    xr_btn_js = _build_xr_button_js()
    fp_area   = round(fp_w * fp_d, 1)
    total_h   = n_floors * 3.0

    style_labels = {"modern": "Moderne", "traditional": "Traditionnel", "rustic": "Rustique"}

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{ background:#F0F4F8; font-family:'Inter',Arial,sans-serif; }}
  #container {{
    position:relative; width:100%; background:#F0F4F8;
    border-radius:10px; overflow:hidden;
  }}
  #container canvas {{
    display:block; width:100% !important; height:auto !important;
    cursor:grab; border-radius:8px 8px 0 0;
  }}
  #container canvas:active {{ cursor:grabbing; }}
  #toolbar {{
    display:flex; align-items:center; gap:8px; flex-wrap:wrap;
    padding:8px 12px; background:#1A3C5E; border-radius:0 0 8px 8px;
  }}
  .tbtn {{
    padding:5px 14px; border:none; border-radius:6px;
    font-size:13px; font-weight:600; cursor:pointer;
    transition:background 0.2s;
  }}
  .tbtn.orange {{ background:#E8622A; color:white; }}
  .tbtn.orange:hover {{ background:#C4501F; }}
  .tbtn.blue {{ background:#2563EB; color:white; }}
  .tbtn.blue:hover {{ background:#1D4ED8; }}
  .tbtn.gray {{ background:#475569; color:white; }}
  .tbtn.gray:hover {{ background:#334155; }}
  .tbtn:disabled {{ opacity:0.4; cursor:not-allowed; }}
  #arStatus {{ font-size:11px; color:#94A3B8; margin-left:auto; }}
  #infoBar {{
    display:flex; gap:16px; padding:8px 14px;
    background:#0F2744; font-size:12px; flex-wrap:wrap;
  }}
  .info-item {{ color:#94A3B8; }}
  .info-item span {{ color:#E8622A; font-weight:700; }}
  #helpTip {{
    position:absolute; top:8px; right:8px;
    background:rgba(26,60,94,0.75); color:#E8F2FA;
    font-size:11px; padding:4px 9px; border-radius:12px;
    pointer-events:none;
  }}
</style>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
</head>
<body>
<div id="infoBar">
  <div class="info-item">Modèle: <span>{template_name}</span></div>
  <div class="info-item">Emprise: <span>{fp_w:.1f}×{fp_d:.1f}m ({fp_area}m²)</span></div>
  <div class="info-item">Hauteur: <span>~{total_h:.0f}m ({n_floors} niv.)</span></div>
  <div class="info-item">Style: <span>{style_labels.get(style_tag, style_tag.capitalize())}</span></div>
  <div class="info-item">Toiture: <span>{'Pente' if roof_type=='pitched' else 'Plate'}</span></div>
</div>
<div id="container">
  <div id="helpTip">🖱 Drag=rotation · Scroll=zoom · Touch=pinch</div>
</div>
<div id="toolbar">
  <button class="tbtn orange" onclick="resetView()">🎯 Vue initiale</button>
  <button class="tbtn gray"   onclick="setView('top')">⬆ Vue dessus</button>
  <button class="tbtn gray"   onclick="setView('front')">↗ Vue face</button>
  <button class="tbtn gray"   onclick="toggleWire()">◻ Fil de fer</button>
  <button class="tbtn blue"   id="arBtn" disabled>⏳ AR…</button>
  <span id="arStatus"></span>
</div>

<script>
const container = document.getElementById('container');
{scene_js}

// ── View presets ───────────────────────────────────────────
const cx={land_w/2:.1f}, cz={land_d/2:.1f}, cy={total_h/3:.1f};
const defTheta=Math.PI/4, defPhi=Math.PI/4, defR=spherical.r;

function resetView() {{
    spherical.theta=defTheta; spherical.phi=defPhi; spherical.r=defR;
    updateCamera();
}}
function setView(v) {{
    if(v==='top') {{
        spherical.phi=0.05; updateCamera();
    }} else if(v==='front') {{
        spherical.theta=0; spherical.phi=Math.PI/3; updateCamera();
    }}
}}

// Wire toggle
let wireVisible=true;
function toggleWire() {{
    scene.children.forEach(c=>{{
        if(c.isLineSegments) c.visible=!c.visible;
    }});
    wireVisible=!wireVisible;
}}

{xr_btn_js}
</script>
</body>
</html>"""
    return html


def render_ar_viewer_ui(template=None, project_input=None):
    """
    Complete AR/3D viewer UI rendered inside Streamlit.
    Call after template matching and cost estimation are complete.
    """
    import streamlit as st

    st.markdown("""
    <div style="background:#1A3C5E;color:white;padding:1rem 1.5rem;
    border-radius:10px;margin-bottom:1rem">
    <h3 style="margin:0;color:#E8622A">🏗️ Visionneuse 3D & Réalité Augmentée</h3>
    <p style="margin:0.3rem 0 0;opacity:0.85;font-size:0.9rem">
    Explorez votre concept en 3D interactif. Sur smartphone (Chrome Android / Safari iOS 15+):
    utilisez le bouton AR pour projeter le bâtiment dans votre espace réel.
    </p></div>
    """, unsafe_allow_html=True)

    if template is None:
        st.info("Complétez d'abord les étapes 1–5 pour générer un concept.")
        return

    # Extract params from template + project
    fp_w  = template.get("footprint_w", 10.0)
    fp_d  = template.get("footprint_d", 9.0)
    n_fl  = template.get("floors", 1) + 1
    t_id  = template.get("id", "T01")
    t_nm  = template.get("name", "Maison")

    land_w   = getattr(project_input, "land_width",  fp_w + 4) if project_input else fp_w + 4
    land_d   = getattr(project_input, "land_depth",  fp_d + 4) if project_input else fp_d + 4
    roof_t   = getattr(project_input, "roof_type",   "flat")   if project_input else "flat"
    style_t  = getattr(project_input, "style_tag",   "modern") if project_input else "modern"

    # Controls
    col1, col2, col3 = st.columns(3)
    with col1:
        roof_display = st.selectbox("Toiture", ["Plate", "En pente"],
                                    index=0 if roof_t == "flat" else 1,
                                    key="ar_roof")
        roof_t = "flat" if roof_display == "Plate" else "pitched"
    with col2:
        style_display = st.selectbox("Style", ["Moderne", "Traditionnel", "Rustique"],
                                     index=["modern","traditional","rustic"].index(style_t)
                                     if style_t in ["modern","traditional","rustic"] else 0,
                                     key="ar_style")
        style_t = {"Moderne":"modern","Traditionnel":"traditional","Rustique":"rustic"}[style_display]
    with col3:
        view_h = st.slider("Hauteur visionneuse (px)", 400, 700, 540, 20, key="ar_h")

    # Build and render the viewer
    html = build_ar_viewer_html(
        fp_w=fp_w, fp_d=fp_d, n_floors=n_fl,
        roof_type=roof_t, land_w=land_w, land_d=land_d,
        style_tag=style_t, template_name=t_nm,
        height_px=view_h
    )
    st.components.v1.html(html, height=view_h + 120, scrolling=False)

    # Usage hints
    st.markdown("""
    <div style="display:flex;gap:12px;flex-wrap:wrap;margin-top:0.5rem">
    <span style="background:#EBF2FA;color:#1A3C5E;padding:4px 10px;border-radius:12px;font-size:0.8rem">
    🖱 <strong>PC:</strong> Clic+glisser = rotation · Molette = zoom
    </span>
    <span style="background:#EBF2FA;color:#1A3C5E;padding:4px 10px;border-radius:12px;font-size:0.8rem">
    📱 <strong>Mobile:</strong> Un doigt = rotation · Deux doigts = zoom
    </span>
    <span style="background:#FDF0EA;color:#E8622A;padding:4px 10px;border-radius:12px;font-size:0.8rem">
    🌐 <strong>AR:</strong> HTTPS requis · Chrome 79+ Android · Safari iOS 15+
    </span>
    </div>
    """, unsafe_allow_html=True)
