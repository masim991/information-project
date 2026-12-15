// 기술 스택: three.js r160(WebGL, 로컬 UMD 파일을 필요할 때 지연 로드). 비행기·부산 지형·공항을
// 코드로 생성하고(값 노이즈 지형, 인스턴싱 나무, 캔버스 절차 텍스처) 스크롤 진행도로 착륙 장면을 그린다.
// WebGL이 없거나 모션 감소 설정이면 정지 이미지로 대체한다.
(() => {
  'use strict';

  const journey = document.querySelector('.journey');
  const canvas = document.querySelector('#flight-depth');
  if (!journey || !canvas) return;
  const flightMount = canvas.parentElement;
  const terminalMount = document.querySelector('#terminal-doors');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const scriptUrl = document.currentScript.src || document.baseURI;
  let threePromise;

  window.loadJourneyThree = () => {
    if (window.THREE) return Promise.resolve(window.THREE);
    threePromise ??= new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.src = new URL('three-r160.min.js', scriptUrl).href;
      script.onload = () => window.THREE ? resolve(window.THREE) : reject(new Error('Three.js unavailable'));
      script.onerror = reject;
      document.head.append(script);
    });
    return threePromise;
  };

  const visibility = new IntersectionObserver(entries => {
    if (!entries.some(entry => entry.isIntersecting) || reduced.matches) return;
    visibility.disconnect();
    // Surveyed ground (real elevation and forest mask, see tools/pack-glb.py); without it the coded hills are used.
    const binary = name => fetch(new URL(`models/${name}`, scriptUrl)).then(reply => reply.ok ? reply.arrayBuffer() : null).catch(() => null);
    // OpenStreetMap building outlines and heights for the same area (see tools/pack-glb.py).
    Promise.all([window.loadJourneyThree(), binary('terrain.bin'), binary('buildings.bin')])
      .then(([T, data, footprints]) => setup(T, data, footprints)).catch(() => journey.removeAttribute('data-camera-loading'));
  });
  visibility.observe(journey);
  reduced.addEventListener('change', () => {
    if (!reduced.matches && !journey.flightRenderer) visibility.observe(journey);
  });

  function setup(T, survey, footprints) {
    const renderer = new T.WebGLRenderer({ canvas, powerPreference: 'high-performance' });
    renderer.outputColorSpace = T.SRGBColorSpace;
    renderer.toneMapping = T.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.15;
    const gl = renderer.getContext();
    const adapter = gl.getExtension('WEBGL_debug_renderer_info');
    const adapterName = adapter ? gl.getParameter(adapter.UNMASKED_RENDERER_WEBGL) : '';
    // Phones get fewer pixels: their high-DPI screens would otherwise shade 2-3x the desktop load.
    const pixelBudget = /software|swiftshader|llvmpipe|basic render/i.test(adapterName) ? 250000 : matchMedia('(pointer: coarse)').matches ? 800000 : 1250000;
    const camera = new T.PerspectiveCamera(58, 1, .027, 2600);
    const point = (x, y, z) => new T.Vector3(x, y, z);
    const clamp = (value, start, end) => T.MathUtils.clamp((value - start) / (end - start), 0, 1);
    const smooth = (value, start, end) => {
      const t = clamp(value, start, end);
      return t * t * (3 - 2 * t);
    };
    const curve = coordinates => new T.CatmullRomCurve3(coordinates.map(xyz => point(...xyz)));
    const material = (color, options = {}) => new T.MeshStandardMaterial({ color, roughness: .65, ...options });
    const mesh = (parent, geometry, surface, x = 0, y = 0, z = 0) => {
      const object = new T.Mesh(geometry, surface);
      object.position.set(x, y, z);
      parent.add(object);
      return object;
    };
    const box = (parent, size, surface, position) => mesh(parent, new T.BoxGeometry(...size), surface, ...position);
    const group = parent => {
      const object = new T.Group();
      parent.add(object);
      return object;
    };
    let seed = 85;
    const random = () => {
      seed = (1664525 * seed + 1013904223) >>> 0;
      return seed / 4294967296;
    };

    function grainTexture(base, strength, kind) {
      const tile = document.createElement('canvas');
      tile.width = tile.height = 128;
      const ctx = tile.getContext('2d');
      const pixels = ctx.createImageData(128,128);
      let noise = 39;
      for (let y = 0; y < 128; y += 1) {
        for (let x = 0; x < 128; x += 1) {
          noise = (1664525 * noise + 1013904223) >>> 0;
          const grit = noise / 4294967296 - .5;
          const weave = kind === 'fabric' ? ((x % 4 < 2 ? 1 : -1) + (y % 3 === 0 ? 1 : -.5)) * 2.2 : 0;
          const grain = kind === 'wood' ? (Math.sin(y * .31 + Math.sin(x * .085) * .8) + Math.sin(y * .79 + x * .04) * .4) * 7 : 0;
          const chips = kind === 'tile' && Math.abs(grit) > .41 ? (grit > 0 ? 15 : -19) : 0;
          const grainValue = grit * strength + weave + grain + chips;
          const index = (y * 128 + x) * 4;
          pixels.data[index] = base[0] + grainValue;
          pixels.data[index + 1] = base[1] + grainValue;
          pixels.data[index + 2] = base[2] + grainValue;
          pixels.data[index + 3] = 255;
        }
      }
      ctx.putImageData(pixels,0,0);
      const map = new T.CanvasTexture(tile);
      map.colorSpace = T.SRGBColorSpace;
      map.wrapS = map.wrapT = T.RepeatWrapping;
      map.anisotropy = Math.min(8,renderer.capabilities.getMaxAnisotropy());
      return map;
    }

    const shadowTile = document.createElement('canvas');
    shadowTile.width = shadowTile.height = 96;
    const shadowInk = shadowTile.getContext('2d');
    const softEdge = shadowInk.createRadialGradient(48,48,4,48,48,47);
    softEdge.addColorStop(0,'rgba(16,23,27,.89)');
    softEdge.addColorStop(.5,'rgba(16,23,27,.46)');
    softEdge.addColorStop(1,'rgba(16,23,27,0)');
    shadowInk.fillStyle = softEdge;
    shadowInk.fillRect(0,0,96,96);
    const groundShadow = new T.CanvasTexture(shadowTile);
    groundShadow.colorSpace = T.SRGBColorSpace;
    function softContact(parent, width, depth, place, opacity) {
      const patch = mesh(parent,new T.PlaneGeometry(width,depth),
        new T.MeshBasicMaterial({map:groundShadow,transparent:true,opacity,depthWrite:false}),...place);
      patch.rotation.x = -Math.PI / 2;
      return patch;
    }

    const world = new T.Scene();
    const skyLight = new T.HemisphereLight('#e2efff', '#796c4a', 2.5);
    const sun = new T.DirectionalLight('#fff0d3', 2.9);
    sun.position.set(180, 240, 120);
    world.add(skyLight, sun);
    const skyUniforms = {
      above: { value: new T.Color() }, horizon: { value: new T.Color() },
      lightDirection: { value: point(0,1,0) }, warmth: { value: 0 },
    };
    const sky = mesh(world, new T.SphereGeometry(1700, 40, 20), new T.ShaderMaterial({
      side: T.BackSide,
      depthWrite: false,
      uniforms: skyUniforms,
      vertexShader: 'varying vec3 vPosition; void main(){vPosition=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}',
      fragmentShader: `
        uniform vec3 above;
        uniform vec3 horizon;
        uniform vec3 lightDirection;
        uniform float warmth;
        varying vec3 vPosition;
        void main() {
          vec3 ray = normalize(vPosition);
          float altitude = smoothstep(-.045,.76,ray.y);
          float glow = pow(max(dot(ray,lightDirection),0.),10.) + .4 * pow(max(dot(ray,lightDirection),0.),42.);
          vec3 color = mix(horizon,above,altitude) + vec3(.44,.22,.07) * glow * warmth;
          gl_FragColor = vec4(color,1.);
          #include <colorspace_fragment>
        }`,
    }));
    sky.renderOrder = -2;
    const sunDisc = mesh(world, new T.SphereGeometry(22, 25, 15), new T.MeshBasicMaterial({ color: '#ffe6a7', fog: false }));
    // Wind sea: a few crossing swells (integer wave numbers so the tile repeats seamlessly) turned into a normal map.
    const swellSize = 256;
    const swellCanvas = document.createElement('canvas');
    swellCanvas.width = swellCanvas.height = swellSize;
    const swellInk = swellCanvas.getContext('2d');
    const swellPixels = swellInk.createImageData(swellSize, swellSize);
    const waves = [[3, 1, 1, .2], [2, -3, .7, 1.3], [5, 2, .45, 2.1], [-4, 7, .3, .6], [9, 4, .2, 3.3], [-11, 6, .14, 4.4], [13, -9, .1, 5.1]];
    const swellField = new Float32Array(swellSize * swellSize);
    for (let y = 0; y < swellSize; y += 1) {
      for (let x = 0; x < swellSize; x += 1) {
        swellField[y * swellSize + x] = waves.reduce((sum, [a, b, h, phase]) => sum + h * Math.sin(2 * Math.PI * (a * x + b * y) / swellSize + phase), 0);
      }
    }
    const swellHeight = (x, y) => swellField[((y + swellSize) % swellSize) * swellSize + (x + swellSize) % swellSize];
    for (let y = 0; y < swellSize; y += 1) {
      for (let x = 0; x < swellSize; x += 1) {
        const dx = swellHeight(x + 1, y) - swellHeight(x - 1, y);
        const dy = swellHeight(x, y + 1) - swellHeight(x, y - 1);
        const length = Math.hypot(dx * 6, dy * 6, 1);
        const index = (y * swellSize + x) * 4;
        swellPixels.data[index] = 128 - 127 * dx * 6 / length;
        swellPixels.data[index + 1] = 128 - 127 * dy * 6 / length;
        swellPixels.data[index + 2] = 128 + 127 / length;
        swellPixels.data[index + 3] = 255;
      }
    }
    swellInk.putImageData(swellPixels, 0, 0);
    const seaSwell = new T.CanvasTexture(swellCanvas);
    seaSwell.wrapS = seaSwell.wrapT = T.RepeatWrapping;
    seaSwell.repeat.set(110, 105);
    const sea = material('#397981', { roughness: .16, metalness: 0, normalMap: seaSwell, normalScale: new T.Vector2(.55, .55) });
    sea.envMapIntensity = .5;
    box(world, [3200, .4, 3050], sea, [0, -1.2, -500]);
    const landShape = new T.Shape();
    const outline = [[-492, 242], [-409, 136], [-324, 111], [-233, 82], [-155, 60], [-101, 137], [-58, 132], [55, 177], [169, 149], [286, 201], [350, 141], [450, -14], [490, -480], [470, -1170], [-594, -1250]];
    outline.forEach(([x, z], index) => index ? landShape.lineTo(x, -z) : landShape.moveTo(x, -z));
    landShape.closePath();
    // Ground textures are drawn once into canvases; a fixed seed keeps the landscape identical on every visit.
    let groundSeed = 5;
    const roll = () => (groundSeed = (1664525 * groundSeed + 1013904223) >>> 0) / 4294967296;
    function tiled(map, x, y) {
      map.wrapS = map.wrapT = T.RepeatWrapping;
      map.repeat.set(x, y);
      return map;
    }
    function speckle(ink, size, amount) {
      const pixels = ink.getImageData(0, 0, size, size);
      for (let i = 0; i < pixels.data.length; i += 4) {
        const grit = (roll() - .5) * amount;
        pixels.data[i] += grit;
        pixels.data[i + 1] += grit;
        pixels.data[i + 2] += grit;
      }
      ink.putImageData(pixels, 0, 0);
    }
    // The Gimhae plain around the airport is paddy fields and white vinyl greenhouses.
    const farmland = tiled(labelTexture(512, 512, ink => {
      ink.fillStyle = '#727551';
      ink.fillRect(0, 0, 512, 512);
      for (let y = 0; y < 512;) {
        const row = 18 + roll() * 30;
        for (let x = 0; x < 512;) {
          const width = 34 + roll() * 80;
          const pick = roll();
          ink.fillStyle = pick < .07 ? '#d5dad4' : pick < .42 ? '#8a8259' : pick < .66 ? '#76874f' : pick < .84 ? '#968c63' : '#66744a';
          ink.fillRect(x + 1.5, y + 1.5, width - 3, row - 3);
          if (pick < .07) {
            ink.fillStyle = '#b5bcb5';
            for (let rib = x + 5; rib < x + width - 3; rib += 6) ink.fillRect(rib, y + 2, 1, row - 4);
          }
          x += width;
        }
        y += row;
      }
      speckle(ink, 512, 22);
    }), 1 / 260, 1 / 260);
    const mown = tiled(labelTexture(256, 256, ink => {
      for (let i = 0; i < 16; i += 1) {
        ink.fillStyle = i % 2 ? '#8a9b6b' : '#7b8e5f';
        ink.fillRect(i * 16, 0, 16, 256);
      }
      speckle(ink, 256, 26);
    }), 1, 14);
    function asphaltTexture(base, stones) {
      return labelTexture(256, 256, ink => {
        ink.fillStyle = base;
        ink.fillRect(0, 0, 256, 256);
        for (let i = 0; i < 70; i += 1) {
          ink.fillStyle = `rgba(${roll() < .5 ? '20,22,24' : '150,150,145'},${.03 + roll() * .05})`;
          ink.beginPath();
          ink.ellipse(roll() * 256, roll() * 256, 10 + roll() * 40, 6 + roll() * 22, roll() * 3, 0, Math.PI * 2);
          ink.fill();
        }
        speckle(ink, 256, 46);
        for (let i = 0; i < stones; i += 1) {
          ink.fillStyle = roll() < .6 ? '#a8a79f' : '#2a2c2d';
          ink.fillRect(roll() * 256, roll() * 256, 1 + roll() * 1.6, 1 + roll() * 1.6);
        }
      });
    }

    // Busan's mountains are granite ridges of 400 to 800 m under red and black pine with oak:
    // ridged noise over the original massing, granite where slopes are steep, gullies shaded.
    const hills = [
      [-250, -80, 145, 67, 166], [-332, -240, 152, 91, 180], [-225, -470, 125, 77, 245],
      [215, -100, 102, 74, 174], [281, -327, 146, 70, 160], [332, -592, 216, 105, 260],
      [232, -975, 226, 102, 235], [-275, -961, 230, 118, 245], [0, -1190, 245, 163, 242],
    ];
    const lattice = (x, z) => {
      let h = Math.imul(x, 374761393) + Math.imul(z, 668265263) | 0;
      h = Math.imul(h ^ h >>> 13, 1274126177);
      return ((h ^ h >>> 16) >>> 0) / 4294967296;
    };
    function valueNoise(x, z) {
      const ix = Math.floor(x);
      const iz = Math.floor(z);
      let fx = x - ix;
      let fz = z - iz;
      fx = fx * fx * (3 - 2 * fx);
      fz = fz * fz * (3 - 2 * fz);
      const a = lattice(ix, iz);
      const b = lattice(ix + 1, iz);
      const c = lattice(ix, iz + 1);
      return a + (b - a) * fx + (c - a) * fz + (a - b - c + lattice(ix + 1, iz + 1)) * fx * fz;
    }
    // Each octave is rotated so the value-noise lattice never lines up into straight ridges.
    function layered(x, z, octaves, ridged) {
      let sum = 0;
      let amplitude = .5;
      let weight = 1;
      for (let o = 0; o < octaves; o += 1) {
        let n = valueNoise(x, z);
        if (ridged) {
          n = (1 - Math.abs(n * 2 - 1)) * weight;
          weight = Math.min(1, n * 1.8);
        }
        sum += n * amplitude;
        [x, z] = [(x * .877 - z * .479) * 2.03 + 17.1, (x * .479 + z * .877) * 2.03 + 3.7];
        amplitude *= .5;
      }
      return sum;
    }
    const flatSites = [[-48, 48, -1015, -20], [20, 125, -890, -240], [-105, -20, -665, -515]];
    function terrainHeight(x, z) {
      let mass = 0;
      hills.forEach(([cx, cz, w, h, depth], i) => {
        const dx = x - cx;
        const dz = z - cz;
        const lx = dx * Math.cos(.13 * i) - dz * Math.sin(.13 * i);
        const lz = dx * Math.sin(.13 * i) + dz * Math.cos(.13 * i);
        const d = (lx / w) ** 2 + (lz / depth) ** 2;
        if (d < 1) mass = Math.max(mass, h * 1.25 * (1 - d) ** 1.25);
      });
      const range = smooth(-z, 1200, 1550) + .75 * smooth(Math.abs(x), 560, 820);
      if (!mass && !range) return -3;
      const warp = 46 * (layered(x / 310, z / 310, 2) - .5);
      // Rounded, weathered ridges: half ridged noise for spurs and gullies, half plain noise for soft domes.
      const relief = .5 * layered((x + warp) / 230, (z - warp) / 230, 4, true) + .5 * layered(x / 190, z / 190, 3);
      let height = Math.max(mass * (.55 + .75 * relief) - 14, range * (80 + 190 * relief));
      height += 4 * (layered(x / 21, z / 21, 3) - .5) * smooth(height, 0, 30);
      for (const [x0, x1, z0, z1] of flatSites) {
        const gap = Math.hypot(Math.max(x0 - x, 0, x - x1), Math.max(z0 - z, 0, z - z1));
        height = Math.min(height, -3 + gap * .45);
      }
      return height < -.4 ? -3 : height;
    }
    const columns = 226;
    const rows = 289;
    // Survey grid: 226 x 289 samples over x -900..900, z -2000..300 (north row first), 1 unit = 8 m.
    // Survey layers: Uint16 height, then Uint8 forest share and Uint8 built-up share per cell.
    const surveyed = survey?.byteLength === columns * rows * 4 ? {
      height: new Uint16Array(survey, 0, columns * rows),
      forest: new Uint8Array(survey, columns * rows * 2, columns * rows),
      town: new Uint8Array(survey, columns * rows * 3)
    } : null;
    function sample(grid, x, z) {
      const u = T.MathUtils.clamp((x + 900) / 1800 * (columns - 1), 0, columns - 1.001);
      const v = T.MathUtils.clamp((z + 2000) / 2300 * (rows - 1), 0, rows - 1.001);
      const c = Math.floor(u);
      const r = Math.floor(v);
      const fu = u - c;
      const fv = v - r;
      const at = (dc, dr) => grid[(r + dr) * columns + c + dc];
      return (at(0, 0) * (1 - fu) + at(1, 0) * fu) * (1 - fv) + (at(0, 1) * (1 - fu) + at(1, 1) * fu) * fv;
    }
    const reliefScale = 2;
    // The airfield, apron and hangars sit on flattened ground just under their slabs.
    const groundHeight = surveyed ? (x, z) => {
      // Real relief, stretched upward so ridges 5-10 km off read at the size the eye remembers from the window.
      let height = (sample(surveyed.height, x, z) / 100 - 10) * reliefScale;
      for (const [x0, x1, z0, z1] of flatSites) {
        const gap = Math.hypot(Math.max(x0 - x, 0, x - x1), Math.max(z0 - z, 0, z - z1));
        height = Math.min(height, -.62 + gap * .3);
      }
      return height;
    } : terrainHeight;
    const terrainGeometry = new T.PlaneGeometry(1800, 2300, columns - 1, rows - 1).rotateX(-Math.PI / 2).translate(0, 0, -850);
    const ground = terrainGeometry.attributes.position;
    const heights = new Float32Array(ground.count);
    const surfaceUv = new Float32Array(ground.count * 2);
    for (let i = 0; i < ground.count; i += 1) {
      heights[i] = groundHeight(ground.getX(i), ground.getZ(i));
      ground.setY(i, heights[i]);
      surfaceUv[i * 2] = ground.getX(i) / 110;
      surfaceUv[i * 2 + 1] = ground.getZ(i) / 110;
    }
    terrainGeometry.setAttribute('uv', new T.Float32BufferAttribute(surfaceUv, 2));
    terrainGeometry.computeVertexNormals();
    const slopeNormal = terrainGeometry.attributes.normal;
    const forest = [];
    const tone = new T.Color();
    const pine = new T.Color('#4a6c40');
    const mixedWood = new T.Color('#6a7d47');
    const oakWood = new T.Color('#8f7d55');
    const granite = new T.Color('#b4ad9c');
    const fringe = new T.Color('#86905c');
    const relief = [];
    for (let i = 0; i < ground.count; i += 1) {
      const x = ground.getX(i);
      const z = ground.getZ(i);
      const y = heights[i];
      const column = i % columns;
      const row = Math.floor(i / columns);
      const around = [column > 0 ? i - 1 : i, column < columns - 1 ? i + 1 : i, row > 0 ? i - columns : i, row < rows - 1 ? i + columns : i];
      const cavity = around.reduce((sum, j) => sum + heights[j], 0) / 4 - y;
      const patch = layered(x / 150, z / 150, 3);
      tone.copy(pine).lerp(mixedWood, smooth(patch, .4, .55)).lerp(oakWood, .75 * smooth(patch, .58, .7));
      const steep = smooth(1 - slopeNormal.getY(i), .3, .55);
      tone.lerp(granite, .6 * steep * smooth(valueNoise(x / 16, z / 16) + y / 500, .75, .95));
      tone.lerp(fringe, 1 - smooth(y, 1, 12));
      tone.multiplyScalar(1 - T.MathUtils.clamp(cavity * .045, -.12, .28));
      forest.push(tone.r, tone.g, tone.b);
      relief.push(1 - T.MathUtils.clamp(cavity * .045, -.12, .28));
    }
    terrainGeometry.setAttribute('color', new T.Float32BufferAttribute(forest, 3));
    // Tree crowns 4 to 7 m across, used for colour and relief, so forested slopes read as canopy under a low sun.
    const crownStamp = document.createElement('canvas');
    crownStamp.width = crownStamp.height = 32;
    const stampInk = crownStamp.getContext('2d');
    const crownShade = stampInk.createRadialGradient(13, 13, 2, 16, 16, 16);
    crownShade.addColorStop(0, 'rgba(250,250,250,.95)');
    crownShade.addColorStop(.6, 'rgba(150,150,150,.85)');
    crownShade.addColorStop(1, 'rgba(70,70,70,0)');
    stampInk.fillStyle = crownShade;
    stampInk.fillRect(0, 0, 32, 32);
    const crowns = tiled(labelTexture(512, 512, ink => {
      ink.fillStyle = '#9a9a9a';
      ink.fillRect(0, 0, 512, 512);
      for (let i = 0; i < 2300; i += 1) {
        const x = roll() * 512;
        const y = roll() * 512;
        const r = 6 + roll() * 9;
        ink.globalAlpha = .82 + roll() * .18;
        for (const ox of [-512, 0, 512]) for (const oy of [-512, 0, 512]) {
          if (x + ox < -r || x + ox > 512 + r || y + oy < -r || y + oy > 512 + r) continue;
          ink.drawImage(crownStamp, x + ox - r, y + oy - r, r * 2, r * 2);
        }
      }
      ink.globalAlpha = 1;
    }), 1, 1);
    crowns.colorSpace = T.NoColorSpace;
    const terrain = mesh(world, terrainGeometry, new T.MeshStandardMaterial({
      vertexColors: true, map: crowns, bumpMap: crowns, bumpScale: 1.1, roughness: .97,
    }));
    terrain.receiveShadow = true;
    // Blender canopy tile (mixed pine and oak crowns seen from ~300 m) replaces the stamped crowns once loaded.
    const canopyLoader = new T.TextureLoader();
    // Surveyed ground carries its own photo, so the crown tiles are only fetched for the coded hills.
    if (!surveyed) canopyLoader.load(new URL('models/canopy.webp', scriptUrl).href, canopy => {
      canopy.colorSpace = T.SRGBColorSpace;
      canopyLoader.load(new URL('models/canopy-height.webp', scriptUrl).href, crownRelief => {
        terrain.material.bumpMap = tiled(crownRelief, 1, 1);
        terrain.material.map = tiled(canopy, 1, 1);
        // The tile is pale on purpose (it multiplies vertex colour); this brings slopes back to forest depth.
        terrain.material.color.set('#a3a3a3');
        terrain.material.bumpScale = 1.6;
        terrain.material.needsUpdate = true;
        requestDraw();
      });
    });
    const hillside = mesh(world, new T.ShapeGeometry(landShape), material('#ffffff', { map: farmland, roughness: .95 }), 0, -.58, 0);
    hillside.rotation.x = -Math.PI / 2;
    if (surveyed) {
      // Sentinel-2 imagery over the surveyed ground: its UVs span the whole map.
      hillside.visible = false;
      terrain.material.bumpMap = null;
      const spread = terrainGeometry.attributes.uv;
      for (let i = 0; i < ground.count; i += 1) spread.setXY(i, (ground.getX(i) + 900) / 1800, 1 - (ground.getZ(i) + 2000) / 2300);
      new T.TextureLoader().load(new URL('models/terrain.webp', scriptUrl).href, photo => {
        photo.colorSpace = T.SRGBColorSpace;
        photo.anisotropy = renderer.capabilities.getMaxAnisotropy();
        terrainGeometry.setAttribute('color', new T.Float32BufferAttribute(relief.flatMap(shade => [shade, shade, shade]), 3));
        terrain.material.map = photo;
        terrain.material.color.set('#ffffff');
        // The photo is ~7 m a pixel, soft close up. Within a few hundred units of the camera a land mask cut from the same
        // photo adds what that blur hides: paddy plots and their bunds, lots and lanes in towns, crown mottling in woods.
        const landClasses = { value: new T.DataTexture(new Uint8Array(4), 1, 1) };
        landClasses.value.needsUpdate = true;
        new T.TextureLoader().load(new URL('models/ground-classes.webp', scriptUrl).href, mask => { landClasses.value = mask; requestDraw(); });
        terrain.material.onBeforeCompile = shader => {
          shader.uniforms.landClasses = landClasses;
          shader.vertexShader = shader.vertexShader
            .replace('#include <common>', '#include <common>\nvarying vec3 vGround;')
            .replace('#include <project_vertex>', '#include <project_vertex>\nvGround = (modelMatrix * vec4(transformed, 1.0)).xyz;');
          shader.fragmentShader = shader.fragmentShader
            .replace('#include <common>', `#include <common>
varying vec3 vGround;
uniform sampler2D landClasses;
float groundHash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float groundNoise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(groundHash(i), groundHash(i + vec2(1, 0)), f.x), mix(groundHash(i + vec2(0, 1)), groundHash(i + 1.0), f.x), f.y);
}`)
            .replace('#include <map_fragment>', `#include <map_fragment>
{
  float reach = 1.0 - smoothstep(90.0, 420.0, distance(vGround, cameraPosition));
  if (reach > 0.0) {
    vec3 land = texture2D(landClasses, vMapUv).rgb;
    vec2 p = vGround.xz;
    float grain = 0.84 + 0.32 * (0.6 * groundNoise(p * 1.7) + 0.4 * groundNoise(p * 6.3));
    // Paddies about 100 x 40 m (12.5 x 5 units), the grid turning slowly across the plain.
    float turn = 0.35 + 0.6 * groundNoise(p / 260.0);
    vec2 plotSize = vec2(10.0, 4.0) + vec2(5.0, 2.0) * groundNoise(p / 180.0 + 7.0);
    vec2 q = mat2(cos(turn), -sin(turn), sin(turn), cos(turn)) * p / plotSize;
    vec2 edge = min(fract(q), 1.0 - fract(q)) * plotSize;
    float bund = (1.0 - smoothstep(0.1, 0.3, min(edge.x, edge.y))) * clamp(1.0 - fwidth(q.y) * 4.0, 0.0, 1.0);
    vec3 paddy = mix(vec3(0.86, 0.96, 0.84), vec3(1.12, 1.05, 0.86), groundHash(floor(q))) * (1.0 - 0.2 * bund);
    vec2 lot = p / 2.6;
    vec2 side = min(fract(lot), 1.0 - fract(lot)) * 2.6;
    float lane = (1.0 - smoothstep(0.12, 0.3, min(side.x, side.y))) * clamp(1.0 - fwidth(lot.x) * 4.0, 0.0, 1.0);
    vec3 block = vec3(0.82 + 0.36 * groundHash(floor(lot))) * (1.0 - 0.38 * lane);
    vec3 woods = vec3(0.72 + 0.5 * groundNoise(p * 2.4));
    vec3 detail = mix(vec3(1.0), paddy, land.r) * mix(vec3(1.0), block, land.b) * mix(vec3(1.0), woods, land.g);
    diffuseColor.rgb *= mix(vec3(1.0), detail * grain, reach);
  }
}`);
        };
        terrain.material.needsUpdate = true;
        requestDraw();
      });
    }

    const runwayGrain = tiled(asphaltTexture('#5c5f60', 900), 4, 60);
    const runway = material('#c9cccc', { map: runwayGrain, bumpMap: runwayGrain, bumpScale: .6, roughness: .9 });
    const marks = material('#e6e9dc', { roughness: .92 });
    const skid = material('#24292a',{transparent:true,opacity:.29,depthWrite:false,roughness:.96});
    box(world, [72, .36, 810], material('#ffffff', { map: mown, roughness: .96 }), [0, -.35, -608]);
    box(world, [43, .24, 760], runway, [0, -.13, -630]);
    const runwayPaint = [-19.5, 19.5].map(x => [x,.002,-630,.29,.021,744]);
    for (let z = -287; z >= -985; z -= 28) runwayPaint.push([0,.006,z,.52,.021,13]);
    for (const x of [-7.6,7.6]) {
      runwayPaint.push([x,.007,-372,2.5,.018,16]);
      for (const z of [-309,-414,-456,-499]) runwayPaint.push([x,.008,z,.53,.016,9.4]);
    }
    for (const z of [-268, -988]) {
      for (let x = -15; x < 17; x += 3.9) runwayPaint.push([x,.006,z,1.35,.022,9]);
    }
    const edgeLights = material('#f7f4d4', { emissive: '#fff0ce', emissiveIntensity: .64 });
    const taxiLights = material('#6ef4bd',{emissive:'#36bb8e',emissiveIntensity:.75});
    const cityLights = material('#f6c898', { emissive: '#f6a548', emissiveIntensity: .15 });
    const unit = new T.BoxGeometry(1, 1, 1);
    const doll = new T.Object3D();
    function instances(parent, surface, transforms, geometry = unit) {
      const crowd = new T.InstancedMesh(geometry, surface, transforms.length);
      transforms.forEach(([x,y,z,w,h,d], index) => {
        doll.position.set(x, y, z);
        doll.scale.set(w, h, d);
        doll.updateMatrix();
        crowd.setMatrixAt(index, doll.matrix);
      });
      parent.add(crowd);
      return crowd;
    }
    instances(world, marks, runwayPaint);
    const tireStreaks = [];
    for (let i = 0; i < 62; i += 1) {
      const side = i % 2 ? 1 : -1;
      const x = side * (1.12 + random() * 4.1);
      tireStreaks.push([x,.013,-360 - random() * 215,.11 + random() * .26,.007,3 + random() * 27]);
    }
    instances(world,skid,tireStreaks);
    const wakes = [];
    for (let i = 0; i < 188; i += 1) {
      wakes.push([-370 + random() * 805, -.983, 168 + random() * 460, 2 + random() * 7,.014,.13 + random() * .28]);
    }
    const ripples = material('#82a6a7', { transparent:true,opacity:.3,depthWrite:false,roughness:.48 });
    instances(world, ripples, wakes);
    const airfieldLamps = [];
    for (let z = -252; z > -1000; z -= 16) {
      for (const side of [-1, 1]) airfieldLamps.push([side * 22.3, .18, z, .65, .26, .65]);
    }
    instances(world, edgeLights, airfieldLamps);
    // Coded hills: crowns only on lower slopes near the airfield. Surveyed ground: every forest the photo shows,
    // so wooded ridges stand up as canopy instead of a flat green print.
    const canopyGroups = [[], [], []];
    // Surveyed ground past ~300 units from the approach: solid, sun-shaded crowns, which read as canopy from afar
    // where thin cards fade to pale specks.
    const distantCanopy = [];
    const treeBudget = surveyed ? (pixelBudget < 1e6 ? 10000 : 22000) : 2400;
    for (let placed = 0, tries = 0; placed < treeBudget && tries < treeBudget * 16; tries += 1) {
      const x = surveyed ? -900 + roll() * 1800 : -520 + roll() * 1040;
      const z = surveyed ? 300 - roll() * 2300 : 60 - roll() * 1300;
      const y = groundHeight(x, z);
      if (surveyed ? y < .5 || roll() * 255 > sample(surveyed.forest, x, z) || (Math.abs(x) < 60 && z < -100 && z > -1200)
        : y < 1.5 || y > 95 || Math.abs(x) < 50) continue;
      if (surveyed && Math.hypot(x, Math.max(z - 280, -1000 - z, 0)) > 300) {
        const crown = 2.4 + roll() * 2.2;
        distantCanopy.push([x, y + crown * .35, z, crown, crown * (.7 + roll() * .4), crown]);
        placed += 1;
        continue;
      }
      const tree = surveyed ? 1.5 + roll() * 1.5 : 2.2 + roll() * 2.6;
      const kind = layered(x / 150, z / 150, 3) > .55 ? 2 : roll() < .5 ? 0 : 1;
      canopyGroups[kind].push([x, y + tree * .55, z, tree * .62, tree * (kind === 2 ? .8 : 1.05), tree * .6]);
      placed += 1;
    }
    const canopy = new T.IcosahedronGeometry(1, 1);
    const roundCrowns = canopyGroups.map((trees, index) => {
      const crown = instances(world, material(['#466340', '#54704a', '#78744d'][index], { roughness: .98, flatShading: true }), trees, canopy);
      crown.castShadow = true;
      return crown;
    });
    if (distantCanopy.length) {
      const woods = instances(world, material('#ffffff', { roughness: 1, flatShading: true }), distantCanopy, new T.IcosahedronGeometry(1, 0));
      woods.userData.distant = true;
      const leaf = new T.Color();
      // Korean hill forest: pine and oak greens, a few browner crowns.
      distantCanopy.forEach((_, index) => woods.setColorAt(index, leaf.setHSL(.23 + roll() * .09, .24 + roll() * .12, .13 + roll() * .07)));
    }
    // Blender-rendered trees (red pine, red pine, black pine, oak) as crossed cards replace the crowns once the atlas loads.
    new T.TextureLoader().load(new URL('models/trees.webp', scriptUrl).href, atlas => {
      atlas.colorSpace = T.SRGBColorSpace;
      const card = cell => {
        const shape = new T.BufferGeometry();
        const [u0, u1] = [cell / 4, (cell + 1) / 4];
        shape.setAttribute('position', new T.Float32BufferAttribute([-.5,0,0, .5,0,0, .5,1,0, -.5,1,0, 0,0,-.5, 0,0,.5, 0,1,.5, 0,1,-.5], 3));
        shape.setAttribute('uv', new T.Float32BufferAttribute([u0,0, u1,0, u1,1, u0,1, u0,0, u1,0, u1,1, u0,1], 2));
        // Upward normals light both cards alike; the atlas already carries the crown's own shading.
        shape.setAttribute('normal', new T.Float32BufferAttribute(Array.from({ length: 8 }, () => [0, 1, 0]).flat(), 3));
        shape.setIndex([0,1,2, 0,2,3, 4,5,6, 4,6,7]);
        return shape;
      };
      const foliage = new T.MeshStandardMaterial({ map: atlas, color: '#aab5a2', alphaTest: .5, side: T.DoubleSide, roughness: .95 });
      const cells = [[], [], [], []];
      canopyGroups.forEach((trees, kind) => trees.forEach(([x, top, z, width], i) => {
        const tree = width / .62;
        const height = tree * (kind === 2 ? 2.3 : 2.6);
        const cell = kind === 2 ? 3 : i % 3 ? kind : 2;
        cells[cell].push([x, top - tree * .55, z, height * .5 * (i % 2 ? 1 : -1), height, height * .5]);
      }));
      cells.forEach((trees, cell) => {
        // No tree grows inside the ~48-unit shadow box around the airliner, so the cards skip the shadow pass.
        const forest = instances(world, foliage, trees, card(cell));
        forest.userData.distant = true;
      });
      roundCrowns.forEach(crown => crown.removeFromParent());
      requestDraw();
    });
    const city = [];
    const windows = [];
    for (let i = 0; i < (surveyed ? 0 : 125); i += 1) {
      const side = i < 85 ? 1 : -1;
      const x = side * (78 + (i % 12) * 11 + random() * 6);
      const z = 116 - Math.floor(i % 83 / 12) * 21 + random() * 10;
      const h = 4 + random() ** 1.5 * 29;
      const w = 4 + random() * 7;
      const d = 4 + random() * 11;
      city.push([x, h / 2 - .4, z, w, h, d]);
      if (h > 8) for (let y = 3; y < h - 1; y += 3.5) windows.push([x,y,z+d/2 + .05,w * .54,.55,.1]);
    }
    const facade = document.createElement('canvas');
    facade.width = 48;
    facade.height = 96;
    const masonry = facade.getContext('2d');
    masonry.fillStyle = '#b0b4ac';
    masonry.fillRect(0,0,48,96);
    for (let y = 4; y < 92; y += 10) {
      masonry.fillStyle = '#d3cec0';
      masonry.fillRect(0,y-2,48,1);
      for (let x = 4; x < 45; x += 10) {
        masonry.fillStyle = (x + y) % 3 ? '#6e8588' : '#566f79';
        masonry.fillRect(x,y,6,6);
      }
    }
    const facadeTexture = new T.CanvasTexture(facade);
    facadeTexture.colorSpace = T.SRGBColorSpace;
    facadeTexture.anisotropy = 4;
    const skyline = instances(world, material('#c4c6b9',{map:facadeTexture}), city);
    city.forEach((_, index) => skyline.setColorAt(index, new T.Color().setHSL(.47 + random() * .13, .13, .36 + random() * .25)));
    const litWindows = instances(world, cityLights, windows);
    // After dark about a third of the facade windows glow; the same grid as the facade so they line up.
    const glow = document.createElement('canvas');
    glow.width = 48;
    glow.height = 96;
    const lamps = glow.getContext('2d');
    lamps.fillStyle = '#000';
    lamps.fillRect(0, 0, 48, 96);
    for (let y = 4; y < 92; y += 10) for (let x = 4; x < 45; x += 10) {
      if (random() > .36) continue;
      lamps.fillStyle = random() < .7 ? '#ffc977' : '#dfeaf2';
      lamps.fillRect(x, y, 6, 6);
    }
    const glowTexture = new T.CanvasTexture(glow);
    glowTexture.colorSpace = T.SRGBColorSpace;
    const townWalls = material('#ffffff', { map: facadeTexture, emissiveMap: glowTexture, emissive: '#ffffff', emissiveIntensity: 0, roughness: .85 });
    const townSurfaces = [townWalls];
    for (const sheet of [facadeTexture, glowTexture]) sheet.wrapS = sheet.wrapT = T.RepeatWrapping;
    if (surveyed) {
      // Towns where the photo shows roofs: low houses and workshops, with apartment slabs where roofs are densest.
      // Blocks share a heading over a few hundred metres, as streets do.
      const blocks = [];
      const step = pixelBudget < 1e6 ? 2 : 1;
      const mapped = new Uint8Array(columns * rows);
      if (footprints) {
        // OpenStreetMap outlines (layout in blender/buildings/FORMAT.md), extruded into one mesh: walls tile the
        // facade, flat roofs in the roof colour of their kind. Heights are real (or levels x 3 m) and, like the
        // relief, stretched so the town reads from the air.
        const data = new DataView(footprints);
        const [count, scale, x0, z0] = [data.getUint32(4, true), data.getFloat32(12, true), data.getFloat32(16, true), data.getFloat32(20, true)];
        const place = [];
        const paint = [];
        const wrap = [];
        const tone = new T.Color();
        const wallTones = ['#c9c4b6', '#e3e0d6', '#c2b49f', '#b7bbbb', '#b9bcb7', '#d3cbb8'];
        const roofTones = ['#8a8b86', '#9fa3a3', '#8c6f61', '#8f9493', '#5f86a3', '#7f8c7d'];
        for (let i = 0, at = 24; i < count; i += 1) {
          const n = data.getUint8(at);
          const kind = data.getUint8(at + 1) >> 2;
          const metres = data.getUint16(at + 2, true) / 10;
          const ring = [];
          for (let k = 0; k < n; k += 1) {
            ring.push(new T.Vector2(x0 + data.getUint16(at + 4 + k * 4, true) * scale, z0 + data.getUint16(at + 6 + k * 4, true) * scale));
          }
          at += 4 + n * 4;
          const levels = ring.map(({ x, y }) => groundHeight(x, y));
          const base = Math.min(...levels) - .4;
          const top = Math.max(...levels) + Math.min(metres, 90) / 8 * 1.6;
          const centre = ring.reduce((sum, v) => sum.add(v), new T.Vector2()).multiplyScalar(1 / n);
          const c = Math.round((centre.x + 900) / 1800 * (columns - 1));
          const r = Math.round((centre.y + 2000) / 2300 * (rows - 1));
          if (c >= 0 && c < columns && r >= 0 && r < rows) mapped[r * columns + c] = 1;
          const wall = tone.set(wallTones[kind] || wallTones[0]).multiplyScalar(.88 + roll() * .2).toArray();
          let run = 0;
          // Walk the ring so every wall and roof triangle faces outward and up, whichever way the outline winds.
          const turning = ring.reduce((sum, v, k) => sum + v.x * ring[(k + 1) % n].y - ring[(k + 1) % n].x * v.y, 0);
          if (turning > 0) ring.reverse();
          for (let k = 0; k < n; k += 1) {
            const a = ring[k];
            const b = ring[(k + 1) % n];
            const span = a.distanceTo(b);
            place.push(a.x, base, a.y, b.x, base, b.y, b.x, top, b.y, a.x, base, a.y, b.x, top, b.y, a.x, top, a.y);
            const [u0, u1, v1] = [run / 2.7, (run + span) / 2.7, (top - base) / 5.4];
            wrap.push(u0, 0, u1, 0, u1, v1, u0, 0, u1, v1, u0, v1);
            for (let v = 0; v < 6; v += 1) paint.push(...wall);
            run += span;
          }
          const roof = tone.set(roofTones[kind] || roofTones[0]).multiplyScalar(.85 + roll() * .25).toArray();
          for (const corners of T.ShapeUtils.triangulateShape(ring, [])) {
            const [a, b, d] = corners.map(v => ring[v]);
            if ((b.y - a.y) * (d.x - a.x) - (b.x - a.x) * (d.y - a.y) < 0) corners.reverse();
            for (const v of corners) {
              place.push(ring[v].x, top, ring[v].y);
              wrap.push(0, 0);
              paint.push(...roof);
            }
          }
        }
        const outline = new T.BufferGeometry();
        outline.setAttribute('position', new T.Float32BufferAttribute(place, 3));
        outline.setAttribute('uv', new T.Float32BufferAttribute(wrap, 2));
        outline.setAttribute('color', new T.Float32BufferAttribute(paint, 3));
        outline.computeVertexNormals();
        const mappedTown = mesh(world, outline, townWalls.clone());
        mappedTown.material.vertexColors = true;
        mappedTown.userData.distant = true;
        townSurfaces.push(mappedTown.material);
      }
      for (let r = 0; r < rows; r += 1) for (let c = (r % step); c < columns; c += step) {
        const share = surveyed.town[r * columns + c] / 255;
        // Mapped blocks already stand here; generic houses fill only the streets OpenStreetMap has not drawn.
        if (share < .35 || mapped[r * columns + c] || mapped[r * columns + c - 1] || mapped[r * columns + c + 1]) continue;
        for (let k = share > .8 ? 2 : 1; k > 0; k -= 1) {
          const x = -900 + (c + roll() - .5) * 1800 / (columns - 1);
          const z = -2000 + (r + roll() - .5) * 2300 / (rows - 1);
          if (flatSites.some(([x0, x1, z0, z1]) => x > x0 - 20 && x < x1 + 20 && z > z0 - 20 && z < z1 + 20)) continue;
          const y = groundHeight(x, z);
          if (y < -.3) continue;
          const tower = share > .9 && roll() < .3;
          const width = tower ? 1.6 + roll() * .6 : 1 + roll() * 1.6;
          const depth = tower ? 4 + roll() * 3 : 1 + roll() * 1.8;
          const height = tower ? 5 + roll() * 6 : .8 + roll() ** 2 * 2.4;
          blocks.push([x, y, z, width, height, depth, valueNoise(x / 90, z / 90) * Math.PI, tower]);
        }
      }
      const town = new T.InstancedMesh(unit, townWalls, blocks.length);
      const tint = new T.Color();
      blocks.forEach(([x, y, z, width, height, depth, turn, tower], index) => {
        doll.position.set(x, y + height / 2 - .5, z);
        doll.rotation.set(0, turn, 0);
        doll.scale.set(width, height + 1, depth);
        doll.updateMatrix();
        town.setMatrixAt(index, doll.matrix);
        // Korean towns from the air: pale concrete slabs, grey and brick low-rise, blue and green painted roofs.
        const paint = tower ? ['#e4e1d8', '#d8d6cf', '#cfd3d4'] : ['#b9b5aa', '#9c9a94', '#a77f6a', '#6f8ea6', '#7d9a86', '#c9c4b6'];
        town.setColorAt(index, tint.set(paint[Math.floor(roll() * paint.length)]).multiplyScalar(.85 + roll() * .2));
      });
      doll.rotation.set(0, 0, 0);
      town.userData.distant = true;
      world.add(town);
    }
    const clouds = group(world);
    // Fair-weather cumulus: sunlit domed tops over a flat, shaded base, painted once per variant.
    const cumulusSheets = [0, 1, 2].map(() => labelTexture(256, 128, ink => {
      const lobes = 7 + Math.floor(random() * 5);
      for (const [shade, rise, alpha] of [['94,108,122', 0, .5], ['236,236,232', 9, .55], ['255,255,252', 18, .5]]) {
        for (let i = 0; i < lobes; i += 1) {
          const t = (i + .5) / lobes;
          const x = 40 + t * 176 + (random() - .5) * 20;
          const r = (16 + 26 * Math.sin(Math.PI * t) + random() * 10) * (1 - rise / 60);
          const y = 104 - r * .6 - rise - Math.sin(Math.PI * t) * 14;
          const lobe = ink.createRadialGradient(x, y, r * .2, x, y, r);
          lobe.addColorStop(0, `rgba(${shade},${alpha})`);
          lobe.addColorStop(1, `rgba(${shade},0)`);
          ink.fillStyle = lobe;
          ink.fillRect(x - r, y - r, r * 2, r * 2);
        }
      }
      ink.globalCompositeOperation = 'destination-out';
      const base = ink.createLinearGradient(0, 100, 0, 116);
      base.addColorStop(0, 'rgba(0,0,0,0)');
      base.addColorStop(1, 'rgba(0,0,0,1)');
      ink.fillStyle = base;
      ink.fillRect(0, 100, 256, 28);
    }));
    const vapor = cumulusSheets.map(map => new T.SpriteMaterial({ map, depthWrite: false, fog: true }));
    for (let i = 0; i < 34; i += 1) {
      const x = -470 + random() * 1020;
      const z = 260 + random() * 740;
      const y = 94 + random() * 73;
      const size = 14 + random() * 32;
      const cloud = new T.Sprite(vapor[i % 3]);
      cloud.position.set(x + size, y + size * .2, z);
      cloud.scale.set(size * 3.4, size * 1.7, 1);
      clouds.add(cloud);
    }

    // Narrow-body airliner, proportioned after the A320 (37.6 m long, 3.95 m wide, 34.1 m span): 1 unit is about 1.3 m.
    // Generic paint only; no airline livery.
    const aircraft = group(world);
    const shell = group(aircraft);
    const cabin = group(aircraft);
    const pearl = new T.MeshPhysicalMaterial({ color: '#eef0ec', roughness: .42, metalness: 0, clearcoat: .85, clearcoatRoughness: .14 });
    const belly = material('#c3c9cb', { roughness: .38, metalness: .2 });
    const aluminum = material('#b4bec3', { roughness: .27, metalness: .55 });
    const wingPaint = material('#c4cacc', { roughness: .42, metalness: .24 });
    const livery = new T.MeshPhysicalMaterial({ color: '#2d5c66', roughness: .45, metalness: 0, clearcoat: .85, clearcoatRoughness: .14 });
    const rubber = material('#1c2124', { roughness: .86 });
    const glass = material('#18242c', { metalness: .55, roughness: .1 });
    const engineDark = material('#2a2f33', { roughness: .5, metalness: .5, side: T.DoubleSide });
    const reflective = [pearl, belly, aluminum, wingPaint, livery, glass, sea];

    const hullRadius = 1.6;
    const hullAxis = .94;
    function fuselageSection(z) {
      if (z < -9.3) {
        const t = Math.max(0, (z + 14.5) / 5.2);
        return [hullRadius * Math.sqrt(Math.max(0, 1 - (1 - t) ** 2.3)), hullAxis - .42 * (1 - t) ** 2];
      }
      if (z > 5.6) {
        const t = Math.min(1, (z - 5.6) / 8.6);
        return [z >= 14.45 ? 0 : .18 + (hullRadius - .18) * (1 - t ** 1.45), hullAxis + .88 * t ** 1.6];
      }
      return [hullRadius, hullAxis];
    }
    const stretch = (from, to, count, bias = 1) => Array.from({ length: count + 1 }, (_, i) => from + (to - from) * (i / count) ** bias);
    const hullStations = [...stretch(-14.5, -9.3, 22, 1.7), ...stretch(-8.3, 4.6, 6).slice(0), ...stretch(5.6, 14.2, 20), 14.45];
    // Seam at the belly, where it is least visible.
    function hullGeometry(stations, angle0 = -Math.PI / 2, angle1 = Math.PI * 1.5, inflate = 0, segments = 48) {
      const positions = [];
      const index = [];
      const columns = segments + 1;
      stations.forEach((z, i) => {
        const [radius, centre] = fuselageSection(z);
        const r = radius && radius + inflate;
        for (let j = 0; j <= segments; j += 1) {
          const a = angle0 + (angle1 - angle0) * j / segments;
          positions.push(Math.cos(a) * r, centre + Math.sin(a) * r, z);
        }
        if (i) for (let j = 0; j < segments; j += 1) {
          const a = (i - 1) * columns + j;
          index.push(a, a + 1, a + columns, a + columns, a + 1, a + columns + 1);
        }
      });
      const geometry = new T.BufferGeometry();
      geometry.setAttribute('position', new T.Float32BufferAttribute(positions, 3));
      geometry.setIndex(index);
      geometry.computeVertexNormals();
      return geometry;
    }
    const degrees = Math.PI / 180;
    mesh(shell, hullGeometry(hullStations), pearl);
    mesh(shell, hullGeometry(stretch(-13.4, 10.5, 60), 205 * degrees, 335 * degrees, .006, 24), belly);
    for (const [from, to] of [[6, 11], [169, 174]]) {
      mesh(shell, hullGeometry(stretch(-12.8, 8.2, 60), from * degrees, to * degrees, .008, 3), livery);
    }
    for (const [z0, z1, a0, a1] of [[-12.25, -11.55, 63, 88], [-12.25, -11.55, 92, 117], [-11.45, -10.8, 40, 58], [-11.45, -10.8, 122, 140]]) {
      mesh(shell, hullGeometry(stretch(z0, z1, 4), a0 * degrees, a1 * degrees, .012, 6), glass);
    }
    const portLine = new T.InstancedMesh(new T.SphereGeometry(1, 10, 6), glass, 46);
    let portCount = 0;
    for (const side of [-1, 1]) {
      for (let k = 0; k < 23; k += 1) {
        doll.position.set(side * 1.451, 1.616, -8.4 + k * .6);
        doll.rotation.set(0, 0, side * 25 * degrees);
        doll.scale.set(.03, .16, .12);
        doll.updateMatrix();
        portLine.setMatrixAt(portCount++, doll.matrix);
      }
    }
    doll.rotation.set(0, 0, 0);
    shell.add(portLine);
    const fairing = mesh(shell, new T.SphereGeometry(1, 40, 18), belly, 0, -.36, -.2);
    fairing.scale.set(1.48, .64, 6.1);

    // Wings, tail and pylons share one builder: NACA four-digit thickness over cosine-spaced chord stations.
    // Each section is [x, y, leading-edge z, chord, thickness ratio]; thickness lies along y, or x for vertical surfaces.
    function liftingSurface(sections, vertical = false, chordSteps = 14) {
      const half = u => 5 * (.2969 * Math.sqrt(u) - .126 * u - .3516 * u * u + .2843 * u ** 3 - .1036 * u ** 4);
      const chord = Array.from({ length: chordSteps + 1 }, (_, i) => (1 - Math.cos(Math.PI * i / chordSteps)) / 2);
      const ring = [...chord.slice().reverse().map(u => [u, 1]), ...chord.slice(1).map(u => [u, -1])];
      const positions = [];
      const index = [];
      sections.forEach(([x, y, z, length, ratio], s) => {
        for (const [u, sign] of ring) {
          const offset = sign * half(u) * ratio * length + (vertical ? 0 : .12 * ratio * length * u * (1 - u));
          positions.push(vertical ? x + offset : x, vertical ? y : y + offset, z + u * length);
        }
        if (s) for (let j = 0; j < ring.length - 1; j += 1) {
          const a = (s - 1) * ring.length + j;
          const b = a + ring.length;
          index.push(a, b, a + 1, b, b + 1, a + 1);
        }
      });
      for (const s of [0, sections.length - 1]) {
        const centre = positions.length / 3;
        const [x, y, z, length] = sections[s];
        positions.push(x, y, z + length * .4);
        for (let j = 0; j < ring.length - 1; j += 1) {
          const a = s * ring.length + j;
          if (s) index.push(centre, a, a + 1); else index.push(centre, a + 1, a);
        }
      }
      // Laying the thickness along x mirrors the handedness, so vertical surfaces flip their winding.
      if (vertical) for (let i = 0; i < index.length; i += 3) [index[i + 1], index[i + 2]] = [index[i + 2], index[i + 1]];
      const geometry = new T.BufferGeometry();
      geometry.setAttribute('position', new T.Float32BufferAttribute(positions, 3));
      geometry.setIndex(index);
      geometry.computeVertexNormals();
      return geometry;
    }
    const dihedral = x => .36 + (x - .9) * .09;
    const wingRoot = -3.3;
    const trailingEdge = x => x < 5 ? 2.6 - (x - .9) * .085 : 2.25 + (x - 5) * .219;
    function hinged(parent, geometry, surface, start, end) {
      const pivot = group(parent);
      pivot.position.copy(start);
      pivot.quaternion.setFromUnitVectors(point(1, 0, 0), end.clone().sub(start).normalize());
      geometry.applyMatrix4(new T.Matrix4().compose(start, pivot.quaternion, point(1, 1, 1)).invert());
      const leaf = group(pivot);
      mesh(leaf, geometry, surface);
      return leaf;
    }
    const wings = group(aircraft);
    const flaps = [];
    const spoilers = [];
    const lampMaterial = (color, opacity = 1) => new T.MeshBasicMaterial({ color, transparent: opacity < 1, opacity });
    for (const side of [-1, 1]) {
      const half = group(wings);
      half.scale.x = side;
      mesh(half, liftingSurface([[.9, dihedral(.9), wingRoot, 5.9, .15], [5, dihedral(5), -1.25, 3.5, .13], [13, dihedral(13), 2.75, 1.25, .11]]), wingPaint);
      mesh(half, liftingSurface([[12.95, dihedral(13), 2.75, 1.25, .1], [13.28, 2.15, 3.35, .85, .1], [13.45, 3.2, 4.05, .45, .09]], true), livery);
      for (const [x0, x1, chord] of [[1.7, 5, .95], [5.1, 10, .75]]) {
        const z0 = trailingEdge(x0) - chord;
        const z1 = trailingEdge(x1) - chord;
        flaps.push(hinged(half, liftingSurface([[x0, dihedral(x0) - .03, z0, chord, .07], [x1, dihedral(x1) - .03, z1, chord, .07]]), aluminum,
          point(x0, dihedral(x0) - .03, z0), point(x1, dihedral(x1) - .03, z1)));
      }
      const top = x => dihedral(x) + .15;
      spoilers.push(hinged(half, liftingSurface([[2.3, top(2.3), .75, .8, .03], [8.5, top(8.5) - .05, 1.55, .75, .03]]), aluminum,
        point(2.3, top(2.3), .75), point(8.5, top(8.5) - .05, 1.55)));
      mesh(half, new T.SphereGeometry(.1, 12, 8), lampMaterial(side < 0 ? '#f94f48' : '#36e29f'), 13.47, 3.18, 4.2);
      const nacelle = group(half);
      nacelle.position.set(4.6, -.12, -4.4);
      const cowl = mesh(nacelle, new T.LatheGeometry([[.64,.42],[.67,.1],[.72,-.02],[.8,.02],[.86,.15],[.91,.7],[.9,1.6],[.84,2.3],[.73,2.85],[.62,3.15],[.55,3.18],[.52,3.5],[.42,3.8],[.3,3.95],[.12,4.15],[0,4.22]].map(([r, y]) => new T.Vector2(r, y)), 40), pearl);
      cowl.rotation.x = Math.PI / 2;
      const duct = mesh(nacelle, new T.CylinderGeometry(.645, .645, .44, 32, 1, true), engineDark, 0, 0, .2);
      duct.rotation.x = Math.PI / 2;
      const fan = mesh(nacelle, new T.CircleGeometry(.64, 32), engineDark, 0, 0, .41);
      fan.rotation.y = Math.PI;
      const spinner = mesh(nacelle, new T.ConeGeometry(.2, .42, 20), aluminum, 0, 0, .2);
      spinner.rotation.x = -Math.PI / 2;
      mesh(half, liftingSurface([[4.6, .55, -3.6, 3.4, .08], [4.6, .86, -2.6, 2.6, .08]], true), pearl);
    }
    mesh(shell, liftingSurface([[0, 2.1, 7.4, 6, .12], [0, 4.4, 9.4, 4, .11], [0, 6.9, 11.6, 2.3, .1]], true), livery);
    for (const side of [-1, 1]) {
      const stabilizer = mesh(shell, liftingSurface([[.3, 1.45, 10.3, 3.2, .11], [4.9, 1.95, 13.1, 1.25, .1]]), wingPaint);
      stabilizer.scale.x = side;
    }

    // Main gear folds inward into the belly, the nose gear forward, as on the A320.
    const wheels = [];
    const mainAxleZ = .9;
    const axleY = -1.45;
    const tireRadius = .42;
    for (const [x, z, radius, mount] of [[-2.9, mainAxleZ, tireRadius, .25], [2.9, mainAxleZ, tireRadius, .25], [0, -9.6, .3, -.55]]) {
      const strut = group(shell);
      strut.position.set(x, mount, z);
      const drop = axleY - (tireRadius - radius) - mount;
      mesh(strut, new T.CylinderGeometry(.07, .07, -drop, 12), aluminum, 0, drop / 2, 0);
      mesh(strut, new T.CylinderGeometry(.12, .12, -drop * .5, 12), aluminum, 0, drop * .25, 0);
      const axle = group(strut);
      axle.position.y = drop;
      for (const side of [-1, 1]) {
        const tire = mesh(axle, new T.CylinderGeometry(radius, radius, .26, 28), rubber, side * .2);
        tire.rotation.z = Math.PI / 2;
        const hub = mesh(axle, new T.CylinderGeometry(radius * .5, radius * .5, .28, 18), aluminum, side * .2);
        hub.rotation.z = Math.PI / 2;
      }
      wheels.push({ strut, axle, radius, nose: z < 0, side: Math.sign(x) });
    }
    for (const part of [shell, wings]) part.traverse(object => { if (object.isMesh) object.castShadow = object.receiveShadow = true; });
    // Airport around runway 36L: markings and lights follow ICAO Annex 14 practice (threshold bars, designation,
    // touchdown and aiming-point marks, approach light centreline and crossbar, a four-box PAPI on the left).
    // The valley east of the runway is the only flat ground between the hills, so the terminal sits there.
    let siteSeed = 211;
    const scatter = () => (siteSeed = (1664525 * siteSeed + 1013904223) >>> 0) / 4294967296;
    function labelTexture(width, height, draw) {
      const sheet = document.createElement('canvas');
      sheet.width = width;
      sheet.height = height;
      draw(sheet.getContext('2d'));
      const map = new T.CanvasTexture(sheet);
      map.colorSpace = T.SRGBColorSpace;
      map.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
      return map;
    }
    function decal(map, width, length, x, z, turn = 0) {
      const paint = mesh(world, new T.PlaneGeometry(width, length), new T.MeshStandardMaterial({
        map, transparent: true, roughness: .92, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2,
      }), x, .004, z);
      paint.rotation.set(-Math.PI / 2, 0, turn);
      paint.receiveShadow = true;
      return paint;
    }
    for (const [label, letter, z, turn] of [['36', 'L', -291, 0], ['18', 'R', -965, Math.PI]]) {
      decal(labelTexture(256, 384, ink => {
        ink.fillStyle = '#e6e9dc';
        ink.textAlign = 'center';
        ink.textBaseline = 'middle';
        ink.font = '700 190px "Arial Narrow", Arial, sans-serif';
        ink.fillText(label, 128, 110);
        ink.fillText(letter, 128, 290);
      }), 10, 15, 0, z, turn);
    }
    const shoulder = material('#80857c', { roughness: .95 });
    for (const side of [-1, 1]) box(world, [4, .22, 760], shoulder, [side * 23.5, -.15, -630]).receiveShadow = true;

    const concreteGrain = grainTexture([168,170,163],15);
    concreteGrain.repeat.set(6,40);
    const concrete = material('#c2c4bc', { map: concreteGrain, roughness: .88 });
    // CC0 photo scans (blender/env3/SOURCES.md) take over from the painted grain once loaded: worn asphalt about
    // 3 units (4 m) a tile on the runway, slab concrete on the aprons.
    for (const [name, surface, across, along, tint] of [['asphalt', runway, 14, 250, '#d2d4d2'], ['concrete', concrete, 6, 40, '#d6d6d0']]) {
      new T.TextureLoader().load(new URL(`models/${name}.webp`, scriptUrl).href, scan => {
        scan.colorSpace = T.SRGBColorSpace;
        scan.wrapS = scan.wrapT = T.RepeatWrapping;
        scan.repeat.set(across, along);
        scan.anisotropy = renderer.capabilities.getMaxAnisotropy();
        surface.map = scan;
        if (surface.bumpMap) surface.bumpMap = scan;
        surface.color.set(tint);
        surface.needsUpdate = true;
        requestDraw();
      });
    }
    const taxiway = material('#767c7a', { map: runwayGrain, roughness: .86 });
    const yellowPaint = material('#d9b437', { roughness: .8 });
    for (const [size, place] of [
      [[10, 1, 560], [32, -.535, -580]], [[16, 1, 12], [29, -.54, -760]], [[16, 1, 12], [29, -.54, -420]], [[44, 1, 300], [61, -.54, -630]],
    ]) box(world, size, place[0] === 61 ? concrete : taxiway, place).receiveShadow = true;
    const taxiPaint = [[32, -.033, -580, .26, .02, 560], [26.5, -.033, -760, 11, .02, .26], [26.5, -.033, -420, 11, .02, .26]];
    for (const z of [-540, -600, -660, -720]) taxiPaint.push([54, -.033, z, 34, .02, .22], [70.5, -.033, z, .22, .02, 6]);
    instances(world, yellowPaint, taxiPaint);

    const greenLights = material('#7dffb4', { emissive: '#2bd47c', emissiveIntensity: .7 });
    const redLights = material('#ff7768', { emissive: '#ff2c1c', emissiveIntensity: .8 });
    const blueLights = material('#7fa4ff', { emissive: '#3c6cff', emissiveIntensity: .6 });
    instances(world, greenLights, Array.from({ length: 17 }, (_, i) => [-20 + i * 2.5, .12, -266.6, .45, .2, .45]));
    instances(world, redLights, Array.from({ length: 17 }, (_, i) => [-20 + i * 2.5, .12, -1009.4, .45, .2, .45]));
    const approach = [];
    const approachPoles = [];
    for (let z = -254; z < -30; z += 12) {
      for (let x = -2; x <= 2; x += 1) approach.push([x, .9, z, .38, .26, .38]);
      approachPoles.push([0, .25, z, .14, 1.1, .14]);
    }
    for (let x = -15; x <= 15; x += 1.5) approach.push([x, .9, -148, .38, .26, .38]);
    instances(world, edgeLights, approach);
    instances(world, material('#7c8173', { roughness: .7 }), approachPoles);
    const housing = material('#4a5154', { roughness: .6 });
    for (let i = 0; i < 4; i += 1) {
      const x = -31 - i * 3;
      box(world, [1.7, .9, 1.2], housing, [x, .3, -330]);
      box(world, [1.2, .45, .06], i < 2 ? redLights : edgeLights, [x, .36, -329.37]);
    }
    instances(world, blueLights, Array.from({ length: 112 }, (_, i) => [i % 2 ? 37.4 : 26.6, .08, -306 - (i >> 1) * 10, .28, .12, .28]));
    instances(world, taxiLights, [
      ...Array.from({ length: 6 }, (_, i) => [22 + i * 2, .03, -760, .24, .07, .24]),
      ...Array.from({ length: 6 }, (_, i) => [22 + i * 2, .03, -420, .24, .07, .24]),
    ]);

    const facadeGlass = material('#4f6f7b', { metalness: .7, roughness: .1 });
    const cladding = material('#d7d9d2', { roughness: .7 });
    const roofMetal = material('#a9b0b2', { roughness: .45, metalness: .35 });
    reflective.push(facadeGlass, roofMetal);
    box(world, [18, 12.6, 270], cladding, [96, 5.7, -635]);
    box(world, [.4, 8.4, 266], facadeGlass, [86.8, 6.4, -635]);
    box(world, [26, .9, 282], roofMetal, [94.5, 12.7, -635]);
    instances(world, material('#5f6d72', { roughness: .4, metalness: .5 }), [
      ...Array.from({ length: 67 }, (_, i) => [86.55, 6.4, -768 + i * 4, .25, 8.6, .22]),
      [86.55, 10.6, -635, .3, .3, 266], [86.55, 2.2, -635, .3, .3, 266],
    ]);
    instances(world, material('#9aa3a4', { roughness: .6 }), Array.from({ length: 9 }, () => [90 + scatter() * 12, 13.6, -750 + scatter() * 230, 2 + scatter() * 3, 1.2, 2 + scatter() * 4]));
    const bridgeSkin = material('#c3c8c6', { roughness: .5, metalness: .3 });
    for (const z of [-540, -600, -660, -720]) {
      box(world, [16, 2.6, 2.5], bridgeSkin, [78.6, 4.5, z]);
      box(world, [16, .45, 2.56], glass, [78.6, 4.9, z]);
      box(world, [2.6, 3, 3.3], bridgeSkin, [70.2, 4.5, z]);
      mesh(world, new T.CylinderGeometry(.38, .45, 3.2, 12), aluminum, 72, 1.6, z);
    }
    const tower = group(world);
    tower.position.set(112, -.6, -430);
    mesh(tower, new T.CylinderGeometry(1.9, 2.6, 30, 20), cladding, 0, 15, 0);
    mesh(tower, new T.CylinderGeometry(4.6, 4.6, .4, 8), roofMetal, 0, 30.2, 0);
    mesh(tower, new T.CylinderGeometry(4.3, 3.7, 4, 8), facadeGlass, 0, 32.4, 0);
    mesh(tower, new T.CylinderGeometry(4.9, 4.9, .6, 8), roofMetal, 0, 34.7, 0);
    box(tower, [.25, 4, .25], aluminum, [0, 37, 0]);
    const hangarSkin = material('#b9bdb6', { roughness: .62, metalness: .3, map: grainTexture([160,164,158], 10) });
    const hangarParts = [];
    for (const z of [-560, -626]) {
      const roof = mesh(world, new T.CylinderGeometry(15, 15, 46, 28, 1, true, 0, Math.PI), hangarSkin, -70, -.4, z);
      roof.rotation.set(0, 0, Math.PI / 2);
      roof.scale.set(.7, 1, 1);
      const apron = box(world, [24, 1, 30], concrete, [-35, -.53, z]);
      apron.receiveShadow = true;
      hangarParts.push(roof, box(world, [.5, 8.6, 29], material('#7d8c90', { roughness: .5, metalness: .4 }), [-47.2, 4, z]), apron);
    }
    const sock = mesh(world, new T.ConeGeometry(.55, 3.6, 16, 1, true), new T.MeshStandardMaterial({
      map: labelTexture(64, 128, ink => { for (let i = 0; i < 5; i += 1) { ink.fillStyle = i % 2 ? '#f4f1e6' : '#ef6a2b'; ink.fillRect(0, i * 25.6, 64, 25.6); } }),
      side: T.DoubleSide, roughness: .8,
    }), -30.4, 5.7, -296);
    sock.rotation.z = Math.PI / 2 + .25;
    box(world, [.18, 6.2, .18], aluminum, [-28.4, 2.9, -296]);
    const mastLights = material('#fff6e0', { emissive: '#ffe3a8', emissiveIntensity: .2 });
    for (const z of [-570, -690]) {
      box(world, [.5, 22, .5], aluminum, [84, 11, z]);
      box(world, [3, .7, 1], mastLights, [83.4, 22, z]);
    }
    instances(world, material('#e8e2c4', { roughness: .6 }), [[64, .55, -548, 2.4, 1.2, 1.4], [61, .55, -612, 3.2, 1.3, 1.6], [67, .45, -705, 2.2, .9, 1.2], [58, .45, -728, 2.2, .9, 1.2]]);
    for (const z of [-600, -720]) {
      const parked = group(world);
      parked.add(shell.clone(), wings.clone());
      parked.position.set(53.5, 1.835, z);
      parked.rotation.y = -Math.PI / 2;
      softContact(world, 30, 27, [53.5, -.02, z], .32);
    }

    const cabinWall = material('#697986', { side:T.DoubleSide,map:grainTexture([147,163,173],11),roughness:.78 });
    const molding = material('#667682', { side:T.DoubleSide,roughness:.56 });
    const ivory = material('#e5dfd0', { side:T.DoubleSide,roughness:.42 });
    function aperture(path, x, y, w, h) {
      path.absellipse(x, y, w / 2, h / 2, 0, Math.PI * 2, true, 0);
      return path;
    }
    const wall = new T.Shape();
    wall.moveTo(-7,.02); wall.lineTo(7,.02); wall.lineTo(7,2.95); wall.lineTo(-7,2.95); wall.closePath();
    for (const z of [-1.74,.62,2.98]) {
      wall.holes.push(aperture(new T.Path(), z, 1.58, 1.44, 1.72));
      const trim = aperture(new T.Shape(), z, 1.58, 1.73, 2.01);
      trim.holes.push(aperture(new T.Path(), z, 1.58, 1.40,1.68));
      const rim = mesh(cabin,new T.ExtrudeGeometry(trim,{depth:.04,bevelEnabled:true,bevelSegments:3,bevelSize:.034,bevelThickness:.038,curveSegments:36}),ivory,1.41);
      rim.rotation.y = -Math.PI / 2;
      const seal = aperture(new T.Shape(), z, 1.58, 1.44,1.72);
      seal.holes.push(aperture(new T.Path(), z, 1.58, 1.36,1.64));
      mesh(cabin,new T.ShapeGeometry(seal,36),molding,1.485).rotation.y = -Math.PI / 2;
      const pane = mesh(cabin,new T.ShapeGeometry(aperture(new T.Shape(),z,1.58,1.36,1.64),36),material('#98bddd',{
        side:T.DoubleSide,transparent:true,opacity:.048,roughness:.18,depthWrite:false,metalness:.12,
      }),1.507);
      pane.rotation.y = -Math.PI / 2;
      box(cabin,[.14,.034,1.25],ivory,[1.439,.705,z]);
      box(cabin,[.021,.36,.018],molding,[1.423,.98,z-.73]);
    }
    mesh(cabin,new T.ShapeGeometry(wall,40),cabinWall,1.5).rotation.y = -Math.PI / 2;
    box(cabin,[3.05,.10,14],cabinWall,[0,.02,0]);
    box(cabin,[3.05,.12,14],cabinWall,[0,2.82,0]);
    box(cabin,[.12,2.84,13.9],cabinWall,[-1.48,1.45,0]);
    box(cabin,[.11,.26,13.9],molding,[1.43,2.64,0]);
    box(cabin,[.055,.031,13.9],new T.MeshBasicMaterial({color:'#a1c9d2'}),[1.376,2.493,0]);
    const fabric = grainTexture([72,91,107],24,'fabric');
    fabric.repeat.set(5,5);
    const navy = material('#8397ab', {map:fabric,roughness:.92});
    const headrest = material('#9fadb9',{map:fabric,roughness:.89});
    for (const z of [-2.25, .07, 2.46]) {
      const seat = mesh(cabin, new T.SphereGeometry(1,21,15),navy, -.40, 1.08, z - .27);
      seat.scale.set(.43,.62,.18);
      const head = mesh(cabin,new T.SphereGeometry(1,20,14),headrest,-.4,1.63,z-.27);
      head.scale.set(.32,.24,.145);
      box(cabin, [.75,.15,.58],navy,[-.4,.6,z+.02]);
      box(cabin,[.09,.11,.57], molding,[.02,.78,z+.08]);
    }
    const shadow = softContact(world,1,1,[0,.019,0],.63);

    const touchdown = .74;
    const runwayY = -.01;
    const approachRate = 1100;
    const runwayTouchZ = 278 - approachRate * touchdown;
    const flareLength = 125;
    const lateral = p => 14 * (smooth(p,.04,.42) - 1);
    const runwayDistance = p => {
      const rolling = Math.max(0, p - touchdown);
      return approachRate * rolling * (1 - rolling / (2 * (1 - touchdown)));
    };
    // Height is derived from main-wheel contact, including the change in pitch.
    function flightPose(p) {
      const remaining = Math.max(0, (touchdown - p) * approachRate);
      const settle = smooth(p,touchdown,.86);
      const pitch = (.018 + .044 * smooth(p,.625,touchdown)) * (1 - settle);
      const mainAxleHeight = axleY * Math.cos(pitch) - mainAxleZ * Math.sin(pitch);
      const flareHeight = remaining < flareLength ? remaining ** 2 / (2 * flareLength) : remaining - flareLength / 2;
      const height = runwayY + tireRadius - mainAxleHeight + flareHeight * .066;
      const x = lateral(p);
      const yaw = -Math.atan2(lateral(Math.min(p + .001,1)) - lateral(Math.max(p - .001,0)),2.2);
      const bank = -.028 * Math.sin(Math.PI * clamp(p,.04,.42));
      const z = p <= touchdown ? 278 - approachRate * p : runwayTouchZ - runwayDistance(p);
      return { x,height,z,pitch,yaw,bank };
    }
    // The keyframes share scroll progress equally, so the camera speed jumped up to 2.6x at each one.
    // A Gaussian blur over progress keeps both ends exact and stays within 0.3 units of the original path.
    function smoothPath(coordinates, sigma = .03, samples = 160) {
      const raw = curve(coordinates);
      const start = raw.getPoint(0);
      const end = raw.getPoint(1);
      const at = p => p < 0 ? start.clone().multiplyScalar(2).sub(raw.getPoint(-p))
        : p > 1 ? end.clone().multiplyScalar(2).sub(raw.getPoint(2 - p)) : raw.getPoint(p);
      const reach = Math.ceil(3 * sigma * samples);
      const kernel = Array.from({ length: 2 * reach + 1 }, (_, j) => Math.exp(-(((j - reach) / samples) ** 2) / (2 * sigma * sigma)));
      const total = kernel.reduce((sum, weight) => sum + weight);
      const smoothed = Array.from({ length: samples + 1 }, (_, i) => kernel.reduce(
        (sum, weight, j) => sum.addScaledVector(at((i + j - reach) / samples), weight / total), point(0,0,0)));
      return new T.CatmullRomCurve3(smoothed, false, 'catmullrom', .5);
    }
    const vantage = smoothPath([[-.97,1.62,1.60],[-.75,1.62,1.36],[1.22,1.63,.67],[4.4,4.24,2.5],[9.62,4.96,6.9],[12.4,5.5,14.4],[9.5,5.05,19.4],[5.1,4.01,24.1],[2.55,3.55,27.1]]);
    const lookAt = smoothPath([[5.1,1.17,-.26],[5,1.38,.16],[8.3,1.57,.48],[10.5,1.93,-10.2],[3.6,1.15,-19],[.14,1.29,-14],[0,1.51,-8],[0,1.42,-10],[0,1.32,-12]]);

    const terminal = new T.Scene();
    const hallLight = new T.HemisphereLight('#e6f4ff','#7a765b',2.55);
    const indoorSun = new T.DirectionalLight('#ffe2af', 3.35);
    indoorSun.position.set(-10,15,-28);
    terminal.add(hallLight, indoorSun);
    terminal.background = new T.Color('#c9dce0');
    // Polished terrazzo-like stone, as in most airport concourses: fine chips in a pale matrix, slightly glossy.
    const tileGrain = tiled(labelTexture(256, 256, ink => {
      ink.fillStyle = '#bfc2bb';
      ink.fillRect(0, 0, 256, 256);
      for (let i = 0; i < 40; i += 1) {
        ink.fillStyle = `rgba(${roll() < .5 ? '150,154,148' : '222,222,214'},.12)`;
        ink.beginPath();
        ink.ellipse(roll() * 256, roll() * 256, 20 + roll() * 50, 12 + roll() * 30, roll() * 3, 0, Math.PI * 2);
        ink.fill();
      }
      for (let i = 0; i < 2600; i += 1) {
        const pick = roll();
        ink.fillStyle = pick < .5 ? '#a4a8a1' : pick < .8 ? '#dcddd5' : pick < .93 ? '#ada592' : '#7c827e';
        ink.fillRect(roll() * 256, roll() * 256, .6 + roll() * 1.1, .6 + roll() * 1.1);
      }
    }), 10, 22);
    const tile = material('#d4d8d1',{map:tileGrain,roughness:.33,metalness:0});
    const rail = material('#516670',{roughness:.32,metalness:.36});
    const plaster = material('#e2dfd2',{roughness:.86,map:grainTexture([213,210,193],12)});
    const grout = material('#85908d',{roughness:.9});
    const fluorescent = new T.MeshBasicMaterial({color:'#fff3d5'});
    const windowsHall = material('#a9cbd0',{transparent:true,opacity:.25,roughness:.18,depthWrite:false,side:T.DoubleSide});
    box(terminal,[30,.22,64],tile,[0,-.11,-15]);
    box(terminal,[30,.25,56],plaster,[0,8,-20]);
    for (let z = 14; z >= -42; z -= 2.3) box(terminal,[30,.012,.019],grout,[0,.012,z]);
    for (let x = -13; x <= 13; x += 2.25) box(terminal,[.018,.012,59],grout,[x,.014,-15]);
    for (let z = -3; z > -44; z -= 6) {
      box(terminal,[30,.23,.34],rail,[0,7.6,z]);
      box(terminal,[12,.07,.16],fluorescent,[0,7.43,z]);
      box(terminal,[1.02,.018,4.8],new T.MeshBasicMaterial({color:'#edf1db',transparent:true,opacity:.075,depthWrite:false}),[0,.016,z-1.8]);
      for (const side of [-1,1]) {
        box(terminal,[.37,7.6,.39],rail,[side * 11.4,3.8,z]);
        box(terminal,[.09,7.3,5.68],windowsHall,[side * 11.56,3.7,z - 2.92]);
        box(terminal,[.17,.11,5.85],rail,[side * 11.53,2.8,z - 2.92]);
        box(terminal,[.41,.065,1.82],rail,[side*8.8,.52,z - 2.65]);
        box(terminal,[.052,.32,1.82],rail,[side*8.99,.70,z - 2.65]);
        softContact(terminal,.98,2.2,[side*8.8,.022,z-2.65],.37);
      }
    }
    box(terminal,[29,8,.28],plaster,[0,4,-45]);
    box(terminal,[21,4.5,.09],material('#89aeb4'),[0,4.5,-44.83]);
    for (let x = -10; x <= 10; x += 2.5) box(terminal,[.09,4.75,.13],rail,[x,4.5,-44.75]);
    for (let x = 3; x <= 9; x += 2.3) {
      box(terminal,[1.61,1.2,1.5],rail,[x,.6,-21.5]);
      box(terminal,[1.7,.10,1.58],plaster,[x,1.23,-21.5]);
      softContact(terminal,2.4,2.1,[x,.021,-21.5],.4);
      box(terminal,[.173,.43,.16],rail,[x+.48,1.55,-21.86]);
      box(terminal,[.60,.34,.051],material('#1d343e'),[x+.48,1.73,-21.81]);
    }
    const signCanvas = document.createElement('canvas');
    signCanvas.width = 768;
    signCanvas.height = 108;
    const lettering = signCanvas.getContext('2d');
    lettering.fillStyle = '#263b47';
    lettering.fillRect(0,0,768,108);
    lettering.fillStyle = '#f1dd95';
    lettering.fillRect(34,22,3,64);
    lettering.fillStyle = '#fbf5dc';
    lettering.textBaseline = 'middle';
    lettering.font = '700 37px "Arial", sans-serif';
    lettering.fillText('Departures',68,54);
    lettering.font = '700 26px "Malgun Gothic", sans-serif';
    lettering.fillText('출발',280,55);
    lettering.fillText('Check-in   ›',568,55);
    const airportSign = new T.CanvasTexture(signCanvas);
    airportSign.colorSpace = T.SRGBColorSpace;
    box(terminal,[6.84,.96,.077],rail,[0,5.15,-10.12]);
    mesh(terminal,new T.PlaneGeometry(6.78,.946),new T.MeshBasicMaterial({map:airportSign}),0,5.15,-10.076);
    for (const x of [-2.8,2.8]) box(terminal,[.057,2.1,.061],rail,[x,6.64,-10.12]);
    const door = group(terminal);
    for (const side of [-1,1]) {
      box(door,[.24,6.2,.37],rail,[side * 4.68,3.07,0]);
      box(door,[.15,6.2,.31],rail,[side * 8,3.07,0]);
      box(door,[3.17,5.85,.09],windowsHall,[side * 6.33,2.96,0]);
    }
    box(door,[16.3,.29,.42],rail,[0,6.22,0]);
    box(door,[15.9,.07,.5],aluminum,[0,.02,0]);
    const leaves = [-1,1].map(side => {
      const panel = group(door);
      panel.position.z = -.18;
      const width = 4.59;
      box(panel,[width,5.77,.064],windowsHall,[0,2.95,0]);
      for (const x of [-width / 2, width / 2]) box(panel,[.10,5.9,.12],rail,[x,2.95,0]);
      for (const y of [.085,5.86]) box(panel,[width,.10,.11],rail,[0,y,0]);
      box(panel,[width - .25,.09,.074],new T.MeshBasicMaterial({color:'#a7c2c3',transparent:true,opacity:.65}),[0,2.39,.045]);
      return { panel, side };
    });
    const desk = group(terminal);
    desk.position.set(0,0,-19.5);
    const oakGrain = grainTexture([158,122,89],13,'wood');
    oakGrain.repeat.set(.9,2.18);
    const oak = material('#96704f',{map:oakGrain,roughness:.49});
    const deskFrame = [box(desk,[4.1,.15,2.13],oak,[0,1.2,0])];
    softContact(desk,4.8,2.62,[0,.024,.08],.58);
    for (const x of [-1.65,1.65]) deskFrame.push(box(desk,[.14,1.15,1.65],rail,[x,.57,0]));
    const cloth = material('#94a69a',{map:grainTexture([83,107,85],22,'fabric'),roughness:.96});
    const paper = material('#fff4d6');
    const folder = group(desk);
    box(folder,[1.9,.048,1.36],cloth,[0,1.302,-.04]);
    for (let i = 0; i < 5; i += 1) {
      box(folder,[1.71,.012,1.16],paper,[.019 * i,1.335 + .009 * i,-.04 + i * .005]);
    }
    const cover = group(folder);
    cover.position.set(-.89,1.395,-.04);
    const coverSheet = new T.PlaneGeometry(1.85, 1.31, 24, 1).rotateX(-Math.PI / 2).translate(.925, 0, 0);
    const coverCloth = cloth.clone();
    coverCloth.side = T.DoubleSide;
    mesh(cover, coverSheet, coverCloth);
    const coverColumns = Array.from({ length: 25 }, () => [0, 0]);
    // Card stock: the free edge trails the hinge while the cover swings over, then lies flat again.
    function bendCover(open) {
      const swing = open * Math.PI * .93;
      const flex = .6 * Math.sin(Math.PI * open);
      const step = 1.85 / 24;
      let x = 0;
      let y = 0;
      for (const [k, column] of coverColumns.entries()) {
        column[0] = x;
        column[1] = y;
        const angle = swing - flex * ((k + .5) / 24) ** 1.4;
        x += Math.cos(angle) * step;
        y += Math.sin(angle) * step;
      }
      const sheet = coverSheet.attributes.position;
      for (let i = 0; i < sheet.count; i += 1) sheet.setXY(i, ...coverColumns[i % 25]);
      sheet.needsUpdate = true;
      coverSheet.computeVertexNormals();
    }
    const ink = material('#b5c3ad');
    for (let i = 0; i < 6; i += 1) box(folder,[i < 2 ? .65 : .92,.001,.012],ink,[.2,1.386,-.40+i*.124]);
    let openFolder = bendCover;
    const hallTrack = smoothPath([[0,2.75,16],[0,2.71,7],[0,2.59,.8],[0,2.56,-5.7],[.45,2.8,-10.4],[.66,3.64,-14.8],[.46,4.00,-16.5]]);
    const hallTarget = smoothPath([[0,2.62,-12],[0,2.48,-14],[0,2.15,-18],[0,1.95,-19.4],[0,1.38,-19.55],[0,1.35,-19.55],[0,1.35,-19.55]]);

    // Real shadows and sky reflections do most of the work of making painted metal read as metal.
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = T.PCFSoftShadowMap;
    const lightDirection = point(0, 1, 0);
    const shadowSize = pixelBudget > 300000 ? 2048 : 1024;
    sun.castShadow = true;
    sun.shadow.mapSize.set(shadowSize, shadowSize);
    Object.assign(sun.shadow.camera, { left: -24, right: 24, top: 24, bottom: -24, near: 200, far: 460 });
    sun.shadow.camera.updateProjectionMatrix();
    sun.shadow.bias = -.0004;
    sun.shadow.normalBias = .035;
    world.add(sun.target);
    world.traverse(object => {
      // Woods and towns lie far outside the shadow box; skipping shadow lookups there saves fill on phones.
      if (object.isMesh && !object.castShadow && object.material !== sea && !object.userData.distant) object.receiveShadow = true;
    });

    const pmrem = new T.PMREMGenerator(renderer);
    const reflectionSky = new T.Scene();
    mesh(reflectionSky, new T.SphereGeometry(40, 32, 16), sky.material);
    const reflectionSun = mesh(reflectionSky, new T.SphereGeometry(2.4, 16, 8), new T.MeshBasicMaterial());
    const reflectionGround = mesh(reflectionSky, new T.CircleGeometry(39, 32), new T.MeshBasicMaterial(), 0, -4, 0);
    reflectionGround.rotation.x = -Math.PI / 2;
    let reflections;
    function refreshReflections() {
      reflections?.dispose();
      reflections = pmrem.fromScene(reflectionSky, .03);
      for (const surface of reflective) {
        if (!surface.envMap) surface.needsUpdate = true;
        surface.envMap = reflections.texture;
      }
    }

    indoorSun.castShadow = true;
    indoorSun.shadow.mapSize.set(shadowSize, shadowSize);
    indoorSun.target.position.set(0, 0, -18);
    indoorSun.position.set(-10, 15, -28).sub(point(0, 0, 0)).normalize().multiplyScalar(45).add(indoorSun.target.position);
    Object.assign(indoorSun.shadow.camera, { left: -18, right: 18, top: 18, bottom: -18, near: 1, far: 100 });
    indoorSun.shadow.camera.updateProjectionMatrix();
    indoorSun.shadow.normalBias = .02;
    terminal.add(indoorSun.target);
    terminal.updateMatrixWorld(true);
    terminal.traverse(object => {
      if (!object.isMesh || object.material.transparent || object.material.isMeshBasicMaterial) return;
      object.receiveShadow = true;
      const height = new T.Box3().setFromObject(object).max.y;
      object.castShadow = height < 3.2;
    });
    // Bounce light from a gradient of the hall's own colours: rendering the hall itself into the
    // environment blocked the main thread for about 450 ms, this takes a few.
    const hallGlow = new T.Scene();
    const hallTones = { above: { value: new T.Color('#f1ecdc') }, horizon: { value: new T.Color('#cfe1e4') }, lightDirection: { value: point(0, 1, 0) }, warmth: { value: 0 } };
    mesh(hallGlow, new T.SphereGeometry(40, 32, 16), new T.ShaderMaterial({ uniforms: hallTones, vertexShader: sky.material.vertexShader, fragmentShader: sky.material.fragmentShader, side: T.BackSide, depthWrite: false }));
    mesh(hallGlow, new T.CircleGeometry(39, 32), new T.MeshBasicMaterial({ color: '#bfc5bc' }), 0, -3, 0).rotation.x = -Math.PI / 2;
    terminal.environment = pmrem.fromScene(hallGlow, .04).texture;
    hallLight.intensity = 2.1;

    const palettes = {
      day: ['#438bd3','#d0ebea','#d3ecff','#ebe6b5','#3b8796','#c6dce3',2.4,3.5,[420,580,-530]],
      afternoon: ['#648aaa','#fbd8a7','#d6e6f2','#ffe0a8','#4b7b87','#c5b9a5',2.25,3.3,[475,126,-605]],
      night: ['#071629','#46627a','#92bbeb','#a4c6f3','#254152','#476177',1.64,1.57,[590,314,-750]],
    };
    let lightMode;
    function applyLight() {
      const mode = document.documentElement.dataset.flightLight || 'afternoon';
      if (mode === lightMode) return;
      lightMode = mode;
      const [above,horizon,ambient,directional,water,haze,ambientPower,sunPower,lightPosition] = palettes[mode];
      skyUniforms.above.value.set(above);
      skyUniforms.horizon.value.set(horizon);
      skyUniforms.lightDirection.value.set(...lightPosition).normalize();
      skyUniforms.warmth.value = mode === 'afternoon' ? .82 : mode === 'day' ? .27 : 0;
      skyLight.color.set(ambient);
      skyLight.intensity = ambientPower;
      sun.color.set(directional);
      sun.intensity = sunPower;
      lightDirection.set(...lightPosition).normalize();
      sun.position.set(...lightPosition);
      sunDisc.position.set(...lightPosition);
      reflectionSun.position.copy(lightDirection).multiplyScalar(34);
      reflectionSun.material.color.set(mode === 'night' ? '#6c7f92' : '#fff1cf');
      reflectionGround.material.color.set(mode === 'night' ? '#141c22' : mode === 'day' ? '#5f6b56' : '#6b6450');
      refreshReflections();
      redLights.emissiveIntensity = mode === 'night' ? 3 : .8;
      greenLights.emissiveIntensity = mode === 'night' ? 2.6 : .7;
      blueLights.emissiveIntensity = mode === 'night' ? 2.4 : .6;
      mastLights.emissiveIntensity = mode === 'night' ? 2.2 : .2;
      sunDisc.material.color.set(mode === 'night' ? '#c9deeb' : '#ffe8b8');
      sunDisc.scale.setScalar(mode === 'night' ? .52 : 1);
      world.fog = new T.FogExp2(haze, mode === 'night' ? .00185 : .00115);
      sea.color.set(water);
      for (const sheet of vapor) sheet.color.set(mode === 'night' ? '#55606e' : mode === 'day' ? '#ffffff' : '#ffe9d2');
      ripples.opacity = mode === 'night' ? .18 : .34;
      edgeLights.emissiveIntensity = mode === 'night' ? 2.9 : .62;
      litWindows.visible = mode === 'night';
      for (const surface of townSurfaces) surface.emissiveIntensity = mode === 'night' ? 1.4 : 0;
      cityLights.emissiveIntensity = mode === 'night' ? 2 : .13;
      indoorSun.intensity = mode === 'night' ? 1.7 : 3.35;
    }

    const position = point(0,0,0);
    const target = point(0,0,0);
    let tick = 0;
    let lastTime = 0;
    let drift = 0;
    let progress = journey.flightDepth?.progress || 0;
    let wantedProgress = progress;
    let progressSpeed = 0;
    const glideTime = .32;
    let terminalStart = 0;
    let terminalDuration = 1;
    let terminalActive = false;
    let usable = true;
    let visible = false;

    function resize() {
      const parent = canvas.parentElement;
      const width = parent.clientWidth;
      const height = parent.clientHeight;
      if (!width || !height) return;
      renderer.setPixelRatio(Math.min(devicePixelRatio, Math.sqrt(pixelBudget / (width * height)), 1.45));
      renderer.setSize(width, height, false);
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
    }

    function drawFlight() {
      const p = progress;
      const pose = flightPose(p);
      aircraft.position.set(pose.x,pose.height,pose.z);
      aircraft.rotation.set(pose.pitch,pose.yaw,pose.bank,'YXZ');
      vantage.getPoint(p, position);
      lookAt.getPoint(p, target);
      const motion = 1 - smooth(p,.04,.27);
      position.y += Math.sin(drift * .34) * .028 * motion;
      position.z += Math.cos(drift * .37) * .035 * motion;
      target.y += Math.sin(drift * .26) * .095 * motion;
      target.z += Math.sin(drift * .31) * .19 * motion;
      clouds.position.x = -Math.sin(drift * .025) * 76;
      seaSwell.offset.set(drift * .011, -drift * .017);
      cabin.visible = position.x < 1.62;
      shell.visible = !cabin.visible;
      const portraitFollow = Math.max(.75 - camera.aspect,0) * smooth(p,.54,.93);
      position.z += 38 * portraitFollow;
      position.y += 2.3 * portraitFollow;
      const flapDrop = smooth(p,.24,.51) * .245;
      for (const flap of flaps) flap.rotation.x = flapDrop;
      for (const spoiler of spoilers) spoiler.rotation.x = -.57 * smooth(p,touchdown,.785);
      for (const wheel of wheels) {
        const extension = smooth(p,wheel.nose ? .31 : .27,wheel.nose ? .50 : .45);
        if (wheel.nose) wheel.strut.rotation.x = (1 - extension) * 1.5;
        else wheel.strut.rotation.z = -wheel.side * (1 - extension) * 1.5;
        wheel.strut.visible = extension > .035;
        const noseStart = runwayDistance(.86);
        const distance = runwayDistance(p) - (wheel.nose ? noseStart : 0);
        wheel.axle.rotation.x = -Math.max(0,distance) / wheel.radius;
      }
      camera.position.copy(position).applyQuaternion(aircraft.quaternion).add(aircraft.position);
      camera.lookAt(target.applyQuaternion(aircraft.quaternion).add(aircraft.position));
      shadow.position.x = aircraft.position.x;
      shadow.position.z = aircraft.position.z;
      const lift = clamp(pose.height,2,27);
      shadow.scale.set(26 + 4 * lift,30 + 7 * lift,1);
      shadow.material.opacity = .34 * (1 - lift);
      // The shadow frustum follows the aircraft so a 2K map stays sharp on the fuselage and runway.
      sun.target.position.copy(aircraft.position);
      sun.position.copy(aircraft.position).addScaledVector(lightDirection, 320);
      const fov = (camera.aspect < .85 ? 61 : 55) + 6 * smooth(p,.19,.63);
      if (camera.fov !== fov) { camera.fov = fov; camera.updateProjectionMatrix(); }
      renderer.render(world,camera);
    }

    function drawTerminal(now) {
      const p = clamp(now, terminalStart, terminalStart + terminalDuration);
      const t = .5 - Math.cos(p * Math.PI) * .5;
      hallTrack.getPoint(t,camera.position);
      camera.lookAt(hallTarget.getPoint(t,target));
      camera.fov = camera.aspect < .85 ? 60 : 53;
      camera.updateProjectionMatrix();
      // Sliding doors start briskly and coast into their stops.
      const separation = (1 - (1 - clamp(p,.16,.55)) ** 3) * 4.75 + 2.29;
      for (const {panel,side} of leaves) panel.position.x = side * separation;
      const open = clamp(p,.66,.98);
      openFolder(open * open * open * (open * (open * 6 - 15) + 10));
      renderer.render(terminal,camera);
    }

    let terminalPrepared = false;

    function requestDraw() {
      if (!tick && usable && !document.hidden) tick = requestAnimationFrame(draw);
    }
    function draw(now) {
      tick = 0;
      if (reduced.matches || (!terminalActive && (journey.hidden || !visible))) return;
      applyLight();
      if (terminalActive) {
        drawTerminal(now);
        if (now - terminalStart < terminalDuration) requestDraw();
      } else {
        const elapsed = Math.min((now - lastTime) / 1000, .15);
        const moving = Math.abs(wantedProgress - progress) > .0004 || Math.abs(progressSpeed) > .002;
        const drifting = progress < .24 && !journey.hasAttribute('data-window-paused');
        if (drifting && !moving && now - lastTime < 36) {
          requestDraw();
          return;
        }
        if (moving) {
          // Critically damped spring: speed carries over between wheel notches, so the camera glides instead of stepping.
          const omega = 2 / glideTime;
          const x = omega * elapsed;
          const decay = 1 / (1 + x + .48 * x * x + .235 * x * x * x);
          const offset = progress - wantedProgress;
          const push = (progressSpeed + omega * offset) * elapsed;
          progressSpeed = (progressSpeed - omega * push) * decay;
          progress = wantedProgress + (offset + push) * decay;
          if (offset * (progress - wantedProgress) < 0) { progress = wantedProgress; progressSpeed = 0; }
        } else {
          progress = wantedProgress;
          progressSpeed = 0;
        }
        if (drifting) drift += Math.min(elapsed,.055);
        drawFlight();
        if (!terminalPrepared && typeof renderer.compileAsync === 'function') {
          terminalPrepared = true;
          // Outdoor scene too: every material compiles in the background, so no part stalls a frame the first time
          // it comes into view.
          // Hull and gear hide while the camera is in the cabin; show them for the compile so they are ready too, and
          // upload every texture now rather than on first sight.
          const hidden = [shell, cabin, ...wheels.map(wheel => wheel.strut)].filter(part => !part.visible);
          hidden.forEach(part => { part.visible = true; });
          for (const scene of [world, terminal]) scene.traverse(object => {
            for (const surface of [object.material].flat()) for (const key of ['map', 'bumpMap', 'normalMap', 'roughnessMap', 'emissiveMap']) {
              if (surface?.[key]?.image) renderer.initTexture(surface[key]);
            }
          });
          renderer.compileAsync(world, camera).catch(() => {});
          renderer.compileAsync(terminal, camera).catch(() => {});
          hidden.forEach(part => { part.visible = false; });
        }
        if (drifting || moving) requestDraw();
      }
      lastTime = now;
    }

    function endTerminal() {
      if (!terminalActive) return;
      terminalActive = false;
      terminalMount.removeAttribute('data-live-camera');
      flightMount.append(canvas);
      resize();
      requestDraw();
    }
    journey.flightRenderer = {
      beginTerminal(duration) {
        if (reduced.matches || !usable) return;
        terminalActive = true;
        terminalDuration = duration;
        terminalStart = performance.now();
        terminalMount.append(canvas);
        terminalMount.setAttribute('data-live-camera','');
        resize();
        requestDraw();
      },
      endTerminal,
    };
    canvas.addEventListener('webglcontextlost', () => {
      usable = false;
      canvas.hidden = true;
      journey.removeAttribute('data-live-camera');
      endTerminal();
    });
    journey.addEventListener('flightdepth', ({detail}) => {
      wantedProgress = detail.progress;
      if (detail.immediate) { progress = wantedProgress; progressSpeed = 0; }
      requestDraw();
    });
    const state = new MutationObserver(requestDraw);
    state.observe(journey,{attributes:true,attributeFilter:['data-window-paused','hidden']});
    state.observe(document.documentElement,{attributes:true,attributeFilter:['data-flight-light']});
    const view = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      if (visible) requestDraw();
    });
    view.observe(flightMount);
    new ResizeObserver(() => { resize(); requestDraw(); }).observe(flightMount);
    document.addEventListener('visibilitychange',requestDraw);
    reduced.addEventListener('change',() => {
      canvas.hidden = reduced.matches || !usable;
      journey.toggleAttribute('data-live-camera',!canvas.hidden);
      if (!canvas.hidden) { resize(); requestDraw(); }
    });

    // Blender models (assets/models/*.glb) replace the coded airliner and folder once loaded; the coded ones stay as fallback.
    const model = name => window.loadJourneyModel(T, new URL(`models/${name}.glb`, scriptUrl).href);
    const shade = root => root.traverse(object => { if (object.isMesh) object.castShadow = object.receiveShadow = true; });
    model('aircraft').then(({ scene, node }) => {
      // Modelled in metres, nose to -z; one unit here is about 1.3 m, main wheels on the coded contact point.
      const body = new T.Group();
      const wingSet = new T.Group();
      for (const holder of [body, wingSet]) {
        holder.scale.setScalar(1 / 1.3);
        holder.position.set(0, axleY - tireRadius, mainAxleZ);
      }
      // Wing parts stay visible from the cabin window; the hull hides while the camera is inside.
      for (const part of [...scene.children]) (/^(wing|flap|nacelle|pylon|fan|spinner|light)/.test(part.name) ? wingSet : body).add(part);
      shell.clear();
      wings.clear();
      shell.add(body);
      wings.add(wingSet);
      shade(body);
      shade(wingSet);
      wheels.length = 0;
      for (const [name, side] of [['gear_main_L', -1], ['gear_main_R', 1], ['gear_nose', 0]]) {
        const strut = node(name);
        for (const axle of strut.children.filter(child => child.name.startsWith('wheel'))) {
          const box = new T.Box3().setFromBufferAttribute(axle.children[0].geometry.attributes.position);
          wheels.push({ strut, axle, radius: (box.max.y - box.min.y) / 2 / 1.3, nose: !side, side });
        }
      }
      for (const part of [body, wingSet]) part.traverse(object => {
        if (!object.isMesh || reflective.includes(object.material)) return;
        reflective.push(object.material);
        object.material.envMap = reflections?.texture || null;
      });
      requestDraw();
    }).catch(() => {}).finally(() => window.requestIdleCallback ? requestIdleCallback(loadScenery, { timeout: 2000 }) : setTimeout(loadScenery, 1000));
    // Airport buildings, hall desk, floor and folder wait until the airliner is in and the page is idle.
    const loadScenery = () => {
      // Hangars and tower are modelled in metres (one unit here is about 1.3 m), hangar doors facing the runway.
      model('hangar').then(({ scene }) => {
        shade(scene);
        for (const z of [-560, -626]) {
          const hangar = scene.clone();
          hangar.scale.setScalar(1 / 1.3);
          hangar.position.set(-70, -.45, z);
          world.add(hangar);
        }
        hangarParts.forEach(part => part.removeFromParent());
        requestDraw();
      }).catch(() => {});
      model('tower').then(({ scene }) => {
        shade(scene);
        scene.scale.setScalar(1 / 1.3);
        tower.clear();
        tower.add(scene);
        requestDraw();
      }).catch(() => {});
      model('desk').then(({ scene }) => {
        shade(scene);
        deskFrame.forEach(part => part.removeFromParent());
        desk.add(scene);
        terminalPrepared = false;
      }).catch(() => {});
      // Blender terrazzo tile is 1 m; a hall unit is about 0.6 m.
      new T.TextureLoader().load(new URL('models/terrazzo.webp', scriptUrl).href, terrazzo => {
        terrazzo.colorSpace = T.SRGBColorSpace;
        tiled(terrazzo, 18, 38);
        tile.map = terrazzo;
        tile.color.set('#ffffff');
        tile.needsUpdate = true;
      });
      loadFolder();
      // Late arrivals (terrain, woods, towns, hangars) get compiled once they are all in.
      setTimeout(() => { terminalPrepared = false; requestDraw(); }, 6000);
    };
    const loadFolder = () => model('documents').then(({ scene, node, animations }) => {
      node('desk').visible = false;
      // A 22 x 31 cm folder at six times scale, spine on the desk centre so it opens symmetrically.
      scene.scale.setScalar(6);
      scene.position.set(.1125 * 6, 1.275, -.04);
      shade(scene);
      folder.clear();
      folder.add(scene);
      const mixer = new T.AnimationMixer(scene);
      const [clip] = animations;
      mixer.clipAction(clip).play();
      openFolder = amount => mixer.setTime(amount * clip.duration);
      openFolder(0);
      terminalPrepared = false;
    }).catch(() => {});

    canvas.hidden = reduced.matches;
    journey.toggleAttribute('data-live-camera',!canvas.hidden);
    journey.removeAttribute('data-camera-loading');
    resize();
    requestDraw();
  }
})();
