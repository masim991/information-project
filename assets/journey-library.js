// 기술 스택: three.js r160(WebGL). 도서관 책장과 안내서 5권을 3D로 그리고, 책을 누르면 꺼내 펼치는
// 장면을 보여 준다. 화면에 가까워질 때만(IntersectionObserver) 로드하며, 실패하면 HTML 책 버튼만 남긴다.
(function () {
  'use strict';

  const canvas = document.querySelector('#library-scene');
  const shelf = document.querySelector('.library-shelf');
  const stack = document.querySelector('.library-stack');
  if (!canvas || !shelf) return;

  const buttons = [...shelf.querySelectorAll('.guide-book')];
  const shelfModel = new URL('models/bookshelf.glb', document.currentScript.src).href;
  const load = new IntersectionObserver(entries => {
    if (!entries.some(entry => entry.isIntersecting)) return;
    load.disconnect();
    window.loadJourneyThree().then(createLibrary).catch(() => { /* Keep the HTML book controls. */ });
  }, { rootMargin: '250px' });
  load.observe(shelf);

  function createLibrary(THREE) {
    const contextOptions = { antialias: true, alpha: true };
    const context = canvas.getContext('webgl2', contextOptions) || canvas.getContext('webgl', contextOptions);
    if (!context) return;
    let renderer;
    try {
      renderer = new THREE.WebGLRenderer({ canvas, context, ...contextOptions });
    } catch {
      return;
    }
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.16;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    const scene = new THREE.Scene();
    scene.add(new THREE.HemisphereLight('#fff2da', '#697773', 1.3));
    const key = new THREE.DirectionalLight('#ffe4bd', 2.5);
    key.position.set(-3.8, 6.2, 4.5);
    key.castShadow = true;
    const shadowSize = matchMedia('(max-width: 640px)').matches ? 512 : 1024;
    key.shadow.mapSize.set(shadowSize, shadowSize);
    Object.assign(key.shadow.camera, { left: -5.5, right: 5.5, top: 4.7, bottom: -4.5, far: 16 });
    key.shadow.normalBias = .025;
    key.shadow.radius = 2;
    scene.add(key);
    const edge = new THREE.DirectionalLight('#d7ebff', .65);
    edge.position.set(4, 3, -4);
    scene.add(edge);
    const camera = new THREE.PerspectiveCamera(37, 1, .1, 40);
    camera.position.set(0, 2.7, 8.7);
    camera.lookAt(0, 1.78, 0);
    const reduced = matchMedia('(prefers-reduced-motion: reduce)');
    const coarse = matchMedia('(pointer: coarse)');
    const ray = new THREE.Raycaster();
    const pointer = new THREE.Vector2();
    const pickable = [];
    const touchTargets = [];
    let frame = 0;
    let enabled = true;
    let hovered = -1;
    let focused = -1;
    let presentedBook = -1;

    function material(color) {
      return new THREE.MeshStandardMaterial({ color, roughness: .84 });
    }

    function box(parent, width, height, depth, surface, x, y, z) {
      const mesh = new THREE.Mesh(new THREE.BoxGeometry(width, height, depth), surface);
      mesh.position.set(x, y, z);
      mesh.castShadow = height >= .25 && depth <= 1.2;
      mesh.receiveShadow = true;
      parent.add(mesh);
      return mesh;
    }

    function woodTexture() {
      const textureCanvas = document.createElement('canvas');
      textureCanvas.width = 512;
      textureCanvas.height = 224;
      const grain = textureCanvas.getContext('2d');
      const base = grain.createLinearGradient(0, 0, 0, 224);
      base.addColorStop(0, '#b78a64');
      base.addColorStop(.55, '#a67754');
      base.addColorStop(1, '#94613f');
      grain.fillStyle = base;
      grain.fillRect(0, 0, 512, 224);
      for (let i = 0; i < 119; i++) {
        const y = (i * 137.3) % 224;
        const wave = Math.sin(i * 1.89) * 5;
        grain.beginPath();
        grain.moveTo(0, y);
        grain.bezierCurveTo(160, y + wave, 312, y - wave, 512, y + wave * .4);
        grain.strokeStyle = i % 4 ? 'rgba(62,33,22,.15)' : 'rgba(253,216,162,.22)';
        grain.lineWidth = i % 9 === 0 ? 1.7 : .6;
        grain.stroke();
      }
      const texture = new THREE.CanvasTexture(textureCanvas);
      texture.colorSpace = THREE.SRGBColorSpace;
      return texture;
    }

    function addPaperGrain(draw, width, height) {
      for (let i = 0; i < 950; i++) {
        const x = (i * 61.71) % width;
        const y = (i * 103.91) % height;
        draw.fillStyle = i % 3 ? 'rgba(36,29,20,.07)' : 'rgba(255,242,213,.13)';
        draw.fillRect(x, y, 1 + (i % 4) * .45, 1);
      }
    }

    const wood = woodTexture();
    const oak = new THREE.MeshStandardMaterial({ color: '#d2b69c', map: wood, roughness: .67 });
    const darkOak = new THREE.MeshStandardMaterial({ color: '#a0836d', map: wood, roughness: .75 });
    const stand = [
      box(scene, 12, .2, 4.2, oak, 0, .06, .05),
      box(scene, 12, .15, .1, darkOak, 0, -.10, 2.12),
      box(scene, 12, .22, .11, darkOak, 0, .28, -1.25),
    ];

    const paper = material('#e9ddbd');
    const linen = material('#ddc6a4');
    const ink = ['#254657', '#355343', '#754731', '#394768', '#67394b'];
    const bookWidth = 1.62;
    const bookHeight = 2.25;
    const bookDepth = .29;
    const shelfFill = ['#a79576', '#7d6855', '#b69e77', '#867a60', '#4f6259'];
    [-4.08, -2.68, -2.31, -.92, -.55, .55, .92, 2.31, 2.68, 4.08].forEach((x, index) => {
      const height = 1.56 + (index % 4) * .14;
      const book = box(scene, .25, height, .85, material(shelfFill[index % shelfFill.length]), x, .16 + height / 2, -.20);
      stand.push(book);
      box(book, .18, .023, .009, linen, 0, height * .28, .428);
      box(book, .18, .023, .009, linen, 0, -height * .28, .428);
    });
    const books = buttons.map((button, index) => {
      const model = new THREE.Group();
      const hinge = new THREE.Group();
      const x = (index - (buttons.length - 1) / 2) * 1.67;
      const angle = Math.PI / 2;
      model.position.set(x, bookHeight / 2 + .17, 0);
      model.rotation.y = angle;
      scene.add(model);
      const binding = material(ink[index]);
      box(model, bookWidth, bookHeight, .055, binding, 0, 0, -bookDepth / 2);
      // Pages are drawn at twice the cover resolution so the contents stay legible once the book is open.
      const page = document.createElement('canvas');
      page.width = 1024;
      page.height = 1400;
      const pageTexture = new THREE.CanvasTexture(page);
      pageTexture.colorSpace = THREE.SRGBColorSpace;
      const pageInk = new THREE.MeshStandardMaterial({ map: pageTexture, roughness: .93 });
      const block = box(model, bookWidth - .125, bookHeight - .13, bookDepth, [paper, paper, paper, paper, pageInk, paper], .017, 0, .004);
      const spineArt = document.createElement('canvas');
      spineArt.width = 144;
      spineArt.height = 720;
      const spineTexture = new THREE.CanvasTexture(spineArt);
      spineTexture.colorSpace = THREE.SRGBColorSpace;
      const spine = new THREE.MeshStandardMaterial({ map: spineTexture, roughness: .63 });
      const spineMesh = box(model, .075, bookHeight, bookDepth + .112,
        [binding, spine, binding, binding, binding, binding], -bookWidth / 2 + .026, 0, 0);
      for (let i = 0; i < 6; i++) {
        box(model, .015, bookHeight - .18, .004, material('#cabb9f'), bookWidth / 2 - .042, 0, -.10 + i * .04);
      }
      hinge.position.set(-bookWidth / 2 + .032, 0, bookDepth / 2 + .033);
      model.add(hinge);
      const art = document.createElement('canvas');
      art.width = 512;
      art.height = 700;
      const texture = new THREE.CanvasTexture(art);
      texture.colorSpace = THREE.SRGBColorSpace;
      const cover = new THREE.MeshStandardMaterial({ map: texture, roughness: .64 });
      const board = box(hinge, bookWidth - .036, bookHeight, .065,
        [binding, binding, binding, binding, cover, linen], (bookWidth - .036) / 2, 0, 0);
      const endpaper = new THREE.PlaneGeometry(bookWidth - .22, bookHeight - .21);
      const leaf = document.createElement('canvas');
      leaf.width = 1024;
      leaf.height = 1400;
      const leafTexture = new THREE.CanvasTexture(leaf);
      leafTexture.colorSpace = THREE.SRGBColorSpace;
      const inner = new THREE.Mesh(endpaper, new THREE.MeshStandardMaterial({ map: leafTexture, roughness: .94, side: THREE.DoubleSide }));
      inner.position.set((bookWidth - .036) / 2, 0, -.034);
      // Face the endpaper into the book so its contents page reads the right way round when the cover opens.
      inner.rotation.y = Math.PI;
      inner.receiveShadow = true;
      hinge.add(inner);
      for (const surface of [board, block, spineMesh, inner]) {
        surface.userData.bookIndex = index;
        pickable.push(surface);
      }
      const target = new THREE.Mesh(new THREE.BoxGeometry(.94, bookHeight, .28), new THREE.MeshBasicMaterial({ visible: false }));
      target.position.set(x, bookHeight / 2 + .17, .82);
      target.userData.bookIndex = index;
      scene.add(target);
      touchTargets.push(target);
      return { button, model, hinge, art, texture, page, pageTexture, leaf, leafTexture, inner, x, angle, progress: 0, spineArt, spineTexture };
    });

    function drawCovers() {
      if (!enabled) return;
      const lang = document.documentElement.lang;
      const font = { ko: 'Gowun Dodum', ja: 'M PLUS Rounded 1c', en: 'Nunito' }[lang] || 'sans-serif';
      books.forEach(({ button, art, texture, spineArt, spineTexture }, index) => {
        const draw = art.getContext('2d');
        const title = button.querySelector('strong').textContent;
        const subtitle = button.querySelector('.book-cover > span').textContent;
        draw.fillStyle = ink[index];
        draw.fillRect(0, 0, 512, 700);
        addPaperGrain(draw, 512, 700);
        draw.fillStyle = 'rgba(0,0,0,.22)';
        draw.fillRect(0, 0, 31, 700);
        draw.strokeStyle = '#d1b779';
        draw.lineWidth = 3;
        draw.strokeRect(58, 55, 398, 588);
        draw.fillStyle = '#f6e8c3';
        draw.textAlign = 'center';
        draw.textBaseline = 'middle';
        draw.font = `700 58px "${font}", sans-serif`;
        draw.fillText(title, 256, 264, 358);
        draw.fillStyle = '#d1b779';
        draw.fillRect(206, 333, 100, 2);
        draw.font = `700 31px "${font}", sans-serif`;
        draw.fillText(subtitle, 256, 421, 334);
        texture.needsUpdate = true;
        const spine = spineArt.getContext('2d');
        spine.fillStyle = ink[index];
        spine.fillRect(0, 0, 144, 720);
        addPaperGrain(spine, 144, 720);
        spine.strokeStyle = '#d1b779';
        spine.lineWidth = 3;
        spine.strokeRect(17, 40, 110, 640);
        spine.save();
        spine.translate(72, 360);
        spine.rotate(-Math.PI / 2);
        spine.fillStyle = '#f6e8c3';
        spine.textAlign = 'center';
        spine.textBaseline = 'middle';
        spine.font = `700 66px "${font}", sans-serif`;
        spine.fillText(title, 0, 0, 544);
        spine.restore();
        spineTexture.needsUpdate = true;
      });
      drawPages();
    }

    const pageWords = {
      ko: { contents: '목차', more: '이어지는 내용은 아래 페이지에서 읽을 수 있어요 ↓' },
      ja: { contents: '目次', more: '続きは下のページで読めます ↓' },
      en: { contents: 'Contents', more: 'Continue reading on the page below ↓' },
    };
    let tocRows = [];
    function paperSheet(draw) {
      draw.setTransform(2, 0, 0, 2, 0, 0);
      const edge = draw.createLinearGradient(0, 0, 512, 0);
      edge.addColorStop(0, '#d8c49e');
      edge.addColorStop(.1, '#f4e8cf');
      edge.addColorStop(.86, '#f7edda');
      edge.addColorStop(1, '#e6d5b8');
      draw.fillStyle = edge;
      draw.fillRect(0, 0, 512, 700);
      addPaperGrain(draw, 512, 700);
      draw.textAlign = 'left';
      draw.textBaseline = 'alphabetic';
    }
    // Korean and English break at spaces; Japanese may break between any two characters.
    function wrap(draw, text, width, lang) {
      const parts = lang === 'ja' ? [...text] : text.split(/(\s+)/);
      const lines = [];
      let line = '';
      for (const part of parts) {
        if (line && draw.measureText(line + part).width > width) {
          lines.push(line.trimEnd());
          line = part.trimStart();
        } else {
          line += part;
        }
      }
      if (line.trim()) lines.push(line.trimEnd());
      return lines;
    }
    // The open book shows the reader's own table of contents (left) and the start of the current entry (right).
    function drawPages() {
      if (!enabled) return;
      const lang = document.documentElement.lang;
      const words = pageWords[lang] || pageWords.en;
      const font = { ko: 'Gowun Dodum', ja: 'M PLUS Rounded 1c', en: 'Nunito' }[lang] || 'sans-serif';
      const reader = document.querySelector('#book-reader');
      const links = reader && !reader.hidden ? [...reader.querySelectorAll('#book-contents a')] : [];
      const entry = document.querySelector('#book-entry');
      tocRows = [];
      books.forEach(({ button, page, pageTexture, leaf, leafTexture }, index) => {
        const title = button.querySelector('strong').textContent;
        const subtitle = button.querySelector('.book-cover > span').textContent;
        const open = button.getAttribute('aria-pressed') === 'true' && links.length > 0;
        const left = leaf.getContext('2d');
        const right = page.getContext('2d');
        paperSheet(left);
        paperSheet(right);
        if (!open) {
          right.fillStyle = ink[index];
          right.font = `700 57px "${font}", sans-serif`;
          right.fillText(title, 62, 170, 388);
          right.font = `700 27px "${font}", sans-serif`;
          right.fillText(subtitle, 62, 231, 388);
          right.fillStyle = '#b69d68';
          right.fillRect(62, 264, 382, 2);
        } else {
          left.fillStyle = ink[index];
          left.font = `700 40px "${font}", sans-serif`;
          left.fillText(words.contents, 58, 108, 396);
          left.fillStyle = '#b69d68';
          left.fillRect(58, 130, 396, 2);
          const row = Math.min(64, 520 / links.length);
          links.forEach((link, item) => {
            const top = 150 + item * row;
            const current = link.getAttribute('aria-current') === 'page';
            if (current) {
              left.fillStyle = ink[index] + '22';
              left.fillRect(48, top + 4, 416, row - 8);
            }
            left.fillStyle = current ? ink[index] : '#3c3a33';
            left.font = `${current ? 800 : 600} ${Math.min(29, row * .45)}px "${font}", sans-serif`;
            left.fillText(link.textContent.trim(), 62, top + row / 2 + 8, 388);
            tocRows.push({ book: index, top, bottom: top + row, link });
          });
          let y = 92;
          right.fillStyle = '#8a7650';
          right.font = `700 19px "${font}", sans-serif`;
          right.fillText(title, 58, y, 396);
          y += 46;
          for (const block of entry.querySelectorAll('h2, h3, h4, p, dt, dd, li')) {
            if (block.closest('.page-sources, .book-source-links, .document-masthead') || !block.textContent.trim()) continue;
            const tag = block.tagName;
            const heading = /H[234]/.test(tag);
            const size = tag === 'H3' || tag === 'H2' ? 40 : heading || tag === 'DT' ? 26 : 23;
            const lead = block.classList.contains('page-lead');
            right.font = `${heading || tag === 'DT' || lead ? 700 : 500} ${size}px "${font}", sans-serif`;
            right.fillStyle = heading ? ink[index] : lead ? '#6d5a35' : '#2f2d28';
            const lines = wrap(right, block.textContent.trim(), 396, lang);
            const step = size * 1.45;
            if (y + step > 610) break;
            for (const text of lines) {
              if (y + step > 610) {
                right.fillText('…', 58, y);
                y = 700;
                break;
              }
              right.fillText(text, 58, y);
              y += step;
            }
            y += heading ? 10 : 14;
          }
          right.fillStyle = '#b69d68';
          right.fillRect(58, 626, 396, 1.5);
          right.fillStyle = '#6d5a35';
          right.font = `700 17px "${font}", sans-serif`;
          right.fillText(words.more, 58, 656, 396);
        }
        pageTexture.needsUpdate = true;
        leafTexture.needsUpdate = true;
      });
      requestDraw();
    }
    let pagesQueued = 0;
    const queuePages = () => { if (!pagesQueued) pagesQueued = requestAnimationFrame(() => { pagesQueued = 0; drawPages(); }); };
    // The table-of-contents rows on the open book's left page work like the HTML contents links.
    function contentsLink() {
      const open = books.find(book => book.button.getAttribute('aria-pressed') === 'true' && book.progress === 1);
      const uv = open && ray.intersectObject(open.inner, false)[0]?.uv;
      if (!uv) return null;
      const y = (1 - uv.y) * 700;
      return tocRows.find(row => row.book === books.indexOf(open) && y >= row.top && y < row.bottom)?.link || null;
    }

    // While a book is read the canvas shrinks to a strip; the camera keeps the full-shelf framing and the strip is a
    // window onto the book row, so the shelf looks the same, only cropped.
    let shelfAspect = 0;
    const rowCentre = new THREE.Vector3();
    function resize() {
      if (!enabled) return;
      const { clientWidth: width, clientHeight: height } = canvas;
      if (!width || !height) return;
      renderer.setPixelRatio(Math.min(devicePixelRatio, 1.65));
      renderer.setSize(width, height, false);
      const strip = stack?.hasAttribute('data-reading');
      // The full shelf's height rule from style.css (.library-scene), so a window resize while reading keeps the framing.
      shelfAspect = width / THREE.MathUtils.clamp(innerWidth * .37, 225, 500);
      camera.aspect = shelfAspect;
      camera.fov = THREE.MathUtils.radToDeg(2 * Math.atan(Math.max(1.91, 4.35 / camera.aspect) / 8.7));
      camera.clearViewOffset();
      if (strip) {
        const fullHeight = width / shelfAspect;
        camera.updateProjectionMatrix();
        const rowY = (1 - rowCentre.set(0, bookHeight / 2 + .17, 0).project(camera).y) / 2 * fullHeight;
        camera.setViewOffset(width, fullHeight, 0, THREE.MathUtils.clamp(rowY - height / 2, 0, fullHeight - height), width, height);
      }
      camera.updateProjectionMatrix();
      // setSize clears the canvas; draw now so the strip does not flash blank while its height animates.
      renderer.render(scene, camera);
      requestDraw();
    }

    function hit(event) {
      const rect = canvas.getBoundingClientRect();
      pointer.set((event.clientX - rect.left) / rect.width * 2 - 1, 1 - (event.clientY - rect.top) / rect.height * 2);
      ray.setFromCamera(pointer, camera);
      const mesh = ray.intersectObjects(pickable, false)[0];
      if (mesh) return mesh.object.userData.bookIndex;
      return coarse.matches ? ray.intersectObjects(touchTargets, false)[0]?.object.userData.bookIndex ?? -1 : -1;
    }

    function requestDraw() {
      if (enabled && !frame) frame = requestAnimationFrame(drawScene);
    }

    let previousTime = 0;
    function drawScene(time) {
      frame = 0;
      const elapsed = Math.min((time - previousTime) / 1000, .042);
      previousTime = time;
      let moving = false;
      // Narrow views have less headroom, so the open book comes forward less and is not cut off at the top.
      const reach = THREE.MathUtils.clamp((camera.aspect - 1.2) / 1.6, 0, 1);
      const selectedIndex = books.findIndex(book => book.button.getAttribute('aria-pressed') === 'true');
      // In the reading strip the book being read closes and stays half out of its slot, marking the open book.
      const reading = stack?.hasAttribute('data-reading');
      const returning = !reduced.matches && books.some((book, index) => index !== selectedIndex && book.progress > .27);
      books.forEach((book, index) => {
        const selected = index === selectedIndex && !returning;
        const target = selected ? (reading ? .3 : 1) : 0;
        const speed = selected ? 1.03 : 1.55;
        const step = elapsed * speed;
        book.progress = reduced.matches ? target : book.progress + THREE.MathUtils.clamp(target - book.progress, -step, step);
        const pull = THREE.MathUtils.smoothstep(book.progress, 0, .37);
        const turn = THREE.MathUtils.smoothstep(book.progress, .30, .69);
        const open = THREE.MathUtils.smoothstep(book.progress, .64, 1);
        const { position, rotation } = book.model;
        const peek = hovered === index || focused === index ? .14 : 0;
        // Once open the book comes further forward so its contents page is large enough to read.
        const depth = .83 * pull + .19 * turn + 1.7 * open * reach + peek * (1 - pull);
        const amount = reduced.matches ? 1 : 1 - Math.exp(-elapsed * 16);
        position.x = THREE.MathUtils.lerp(book.x, .31, turn);
        position.z = THREE.MathUtils.lerp(position.z, depth, amount);
        position.y = bookHeight / 2 + .17 + .24 * turn + .3 * open * reach;
        rotation.y = THREE.MathUtils.lerp(book.angle, .03, turn);
        book.hinge.rotation.y = -2.8 * open;
        moving ||= book.progress !== target || Math.abs(position.z - depth) > .002;
      });
      renderer.render(scene, camera);
      if (selectedIndex < 0) presentedBook = -1;
      if (selectedIndex !== presentedBook && books[selectedIndex]?.progress === 1) {
        presentedBook = selectedIndex;
        canvas.dispatchEvent(new CustomEvent('journeybookopened', { detail: books[selectedIndex].button.dataset.journeyBook }));
      }
      if (moving && !reduced.matches) requestDraw();
    }

    const resizeWatcher = new ResizeObserver(resize);
    const stateWatcher = new MutationObserver(records => {
      if (records.some(record => record.target === document.documentElement)) {
        drawCovers();
        document.fonts.ready.then(() => { if (enabled) drawCovers(); });
      }
      requestDraw();
    });
    canvas.addEventListener('pointermove', event => {
      const book = hit(event);
      canvas.style.cursor = contentsLink() || book >= 0 ? 'pointer' : '';
      if (book === hovered) return;
      hovered = book;
      requestDraw();
    });
    canvas.addEventListener('pointerleave', () => { hovered = -1; requestDraw(); });
    canvas.addEventListener('click', event => {
      const index = hit(event);
      const link = contentsLink();
      if (link) link.click();
      else if (index >= 0) buttons[index].click();
    });
    shelf.addEventListener('focusin', event => {
      focused = buttons.indexOf(event.target);
      requestDraw();
    });
    shelf.addEventListener('focusout', () => { focused = -1; requestDraw(); });
    canvas.addEventListener('webglcontextlost', event => {
      event.preventDefault();
      enabled = false;
      cancelAnimationFrame(frame);
      frame = 0;
      canvas.hidden = true;
    });
    canvas.addEventListener('webglcontextrestored', () => {
      enabled = true;
      canvas.hidden = false;
      resize();
      drawCovers();
    });
    reduced.addEventListener('change', requestDraw);
    stateWatcher.observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
    if (stack) stateWatcher.observe(stack, { attributes: true, attributeFilter: ['data-reading'] });
    buttons.forEach(button => stateWatcher.observe(button, { attributes: true, attributeFilter: ['aria-pressed'] }));
    const pageWatcher = new MutationObserver(queuePages);
    for (const id of ['#book-entry', '#book-contents']) {
      const node = document.querySelector(id);
      if (node) pageWatcher.observe(node, { childList: true, subtree: true, attributes: true, attributeFilter: ['aria-current'] });
    }
    // Blender bookshelf (assets/models/bookshelf.glb) replaces the coded board and filler books once loaded.
    // The five guide books stay coded: their covers are drawn per language and they carry the pull-and-open motion.
    window.loadJourneyModel(THREE, shelfModel).then(({ scene: model }) => {
      // Seven times scale makes the 37 cm middle shelf tall enough for a guide book lifted out of it.
      model.scale.setScalar(7);
      model.position.set(0, .16 - .9 * 7, -.31);
      model.updateMatrixWorld(true);
      const span = new THREE.Box3();
      model.traverse(object => {
        if (object.name.startsWith('book_')) object.visible = false;
        if (!object.isMesh) return;
        object.castShadow = object.name !== 'bookshelf_case';
        object.receiveShadow = true;
        if (!object.name.startsWith('fill_book')) return;
        span.setFromObject(object);
        if (span.min.y > 0 && span.min.y < 1 && books.some(({ x }) => span.max.x > x - .36 && span.min.x < x + .36)) object.visible = false;
      });
      stand.forEach(part => part.removeFromParent());
      scene.add(model);
      requestDraw();
    }).catch(() => { /* Keep the coded shelf. */ });
    canvas.hidden = false;
    resizeWatcher.observe(canvas);
    resize();
    drawCovers();
    document.fonts.ready.then(() => { if (enabled) drawCovers(); });
  }
})();
