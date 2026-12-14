// 기술 스택: three.js r160 UMD용 GLB 로더. tools/pack-glb.py가 만든 assets/models/*.glb(블렌더 모델)를 읽는다.
// shortcut: 이 모델들이 쓰는 기능만 지원한다(삼각형 메시, PBR+clearcoat/sheen/emissive_strength, WebP 텍스처,
// 스킨, TRS 애니메이션). 다른 GLB를 쓰게 되면 three.js 공식 GLTFLoader로 바꾼다.
(() => {
  'use strict';

  const sizes = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
  const arrays = { 5121: Uint8Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };

  window.loadJourneyModel = async (T, url) => {
    const response = await fetch(url);
    if (!response.ok) throw new Error(`${url}: ${response.status}`);
    const data = await response.arrayBuffer();
    const view = new DataView(data);
    if (view.getUint32(0, true) !== 0x46546C67) throw new Error(`${url}: not a GLB`);
    const jsonLength = view.getUint32(12, true);
    const gltf = JSON.parse(new TextDecoder().decode(new Uint8Array(data, 20, jsonLength)));
    const bin = 28 + jsonLength;

    const bytes = index => {
      const { byteOffset = 0, byteLength, byteStride } = gltf.bufferViews[index];
      if (byteStride) throw new Error(`${url}: interleaved buffers are not supported`);
      return data.slice(bin + byteOffset, bin + byteOffset + byteLength);
    };
    const accessor = index => {
      const { bufferView, byteOffset = 0, componentType, count, type, normalized } = gltf.accessors[index];
      const Typed = arrays[componentType];
      return { array: new Typed(bytes(bufferView), byteOffset, count * sizes[type]), size: sizes[type], normalized };
    };

    const textures = await Promise.all((gltf.textures || []).map(async ({ sampler, extensions }) => {
      const image = gltf.images[extensions.EXT_texture_webp.source];
      const bitmap = await createImageBitmap(new Blob([bytes(image.bufferView)], { type: image.mimeType }),
        { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
      const texture = new T.Texture(bitmap);
      texture.flipY = false;
      const { wrapS = 10497, wrapT = 10497 } = gltf.samplers?.[sampler] || {};
      texture.wrapS = wrapS === 33071 ? T.ClampToEdgeWrapping : wrapS === 33648 ? T.MirroredRepeatWrapping : T.RepeatWrapping;
      texture.wrapT = wrapT === 33071 ? T.ClampToEdgeWrapping : wrapT === 33648 ? T.MirroredRepeatWrapping : T.RepeatWrapping;
      texture.needsUpdate = true;
      return texture;
    }));
    const map = (info, colorSpace = T.NoColorSpace) => {
      if (!info) return null;
      const texture = textures[info.index].clone();
      texture.colorSpace = colorSpace;
      texture.needsUpdate = true;
      return texture;
    };

    const materials = (gltf.materials || []).map(source => {
      const pbr = source.pbrMetallicRoughness || {};
      const ext = source.extensions || {};
      const physical = ext.KHR_materials_clearcoat || ext.KHR_materials_sheen;
      const surface = new (physical ? T.MeshPhysicalMaterial : T.MeshStandardMaterial)({
        name: source.name,
        metalness: pbr.metallicFactor ?? 1,
        roughness: pbr.roughnessFactor ?? 1,
        map: map(pbr.baseColorTexture, T.SRGBColorSpace),
        side: source.doubleSided ? T.DoubleSide : T.FrontSide,
      });
      const [r, g, b, a] = pbr.baseColorFactor || [1, 1, 1, 1];
      surface.color.setRGB(r, g, b);
      surface.opacity = a;
      surface.transparent = source.alphaMode === 'BLEND';
      if (source.alphaMode === 'MASK') surface.alphaTest = source.alphaCutoff ?? .5;
      surface.metalnessMap = surface.roughnessMap = map(pbr.metallicRoughnessTexture);
      surface.normalMap = map(source.normalTexture);
      if (source.normalTexture?.scale) surface.normalScale.setScalar(source.normalTexture.scale);
      if (source.emissiveFactor) surface.emissive.setRGB(...source.emissiveFactor);
      surface.emissiveIntensity = ext.KHR_materials_emissive_strength?.emissiveStrength ?? 1;
      if (ext.KHR_materials_clearcoat) {
        surface.clearcoat = ext.KHR_materials_clearcoat.clearcoatFactor ?? 0;
        surface.clearcoatRoughness = ext.KHR_materials_clearcoat.clearcoatRoughnessFactor ?? 0;
      }
      if (ext.KHR_materials_sheen) {
        surface.sheen = 1;
        surface.sheenColor.setRGB(...(ext.KHR_materials_sheen.sheenColorFactor || [0, 0, 0]));
        surface.sheenRoughness = ext.KHR_materials_sheen.sheenRoughnessFactor ?? 0;
      }
      return surface;
    });

    const attributes = { POSITION: 'position', NORMAL: 'normal', TEXCOORD_0: 'uv', JOINTS_0: 'skinIndex', WEIGHTS_0: 'skinWeight' };
    const geometry = primitive => {
      if ((primitive.mode ?? 4) !== 4) throw new Error(`${url}: only triangle meshes are supported`);
      const shape = new T.BufferGeometry();
      for (const [key, name] of Object.entries(attributes)) {
        if (primitive.attributes[key] === undefined) continue;
        const { array, size, normalized } = accessor(primitive.attributes[key]);
        shape.setAttribute(name, new T.BufferAttribute(array, size, normalized));
      }
      if (primitive.indices !== undefined) shape.setIndex(new T.BufferAttribute(accessor(primitive.indices).array, 1));
      return shape;
    };

    const joints = new Set((gltf.skins || []).flatMap(skin => skin.joints));
    const nodes = gltf.nodes.map((source, index) => {
      const node = joints.has(index) ? new T.Bone() : new T.Group();
      node.name = source.name || '';
      if (source.matrix) new T.Matrix4().fromArray(source.matrix).decompose(node.position, node.quaternion, node.scale);
      if (source.translation) node.position.fromArray(source.translation);
      if (source.rotation) node.quaternion.fromArray(source.rotation);
      if (source.scale) node.scale.fromArray(source.scale);
      for (const primitive of source.mesh === undefined ? [] : gltf.meshes[source.mesh].primitives) {
        const Mesh = source.skin === undefined ? T.Mesh : T.SkinnedMesh;
        const part = new Mesh(geometry(primitive), materials[primitive.material] || new T.MeshStandardMaterial());
        part.name = node.name;
        node.add(part);
      }
      return node;
    });
    gltf.nodes.forEach((source, index) => {
      for (const child of source.children || []) nodes[index].add(nodes[child]);
    });

    const scene = new T.Group();
    for (const index of gltf.scenes[gltf.scene || 0].nodes) scene.add(nodes[index]);
    scene.updateMatrixWorld(true);
    gltf.nodes.forEach((source, index) => {
      if (source.skin === undefined) return;
      const skin = gltf.skins[source.skin];
      const inverse = skin.inverseBindMatrices === undefined ? null : accessor(skin.inverseBindMatrices).array;
      const skeleton = new T.Skeleton(skin.joints.map(joint => nodes[joint]),
        skin.joints.map((_, i) => inverse ? new T.Matrix4().fromArray(inverse, i * 16) : new T.Matrix4()));
      // glTF skins ignore the mesh's own transform: bind with identity so joints alone place the vertices.
      for (const part of nodes[index].children) if (part.isSkinnedMesh) { part.bind(skeleton, new T.Matrix4()); part.frustumCulled = false; }
    });

    const tracks = { translation: ['position', T.VectorKeyframeTrack], rotation: ['quaternion', T.QuaternionKeyframeTrack], scale: ['scale', T.VectorKeyframeTrack] };
    const animations = (gltf.animations || []).map(animation => new T.AnimationClip(animation.name, -1,
      animation.channels.filter(channel => tracks[channel.target.path]).map(({ sampler, target }) => {
        const { input, output, interpolation } = animation.samplers[sampler];
        const [property, Track] = tracks[target.path];
        return new Track(`${nodes[target.node].uuid}.${property}`, accessor(input).array, accessor(output).array,
          interpolation === 'STEP' ? T.InterpolateDiscrete : T.InterpolateLinear);
      })));

    return { scene, animations, node: name => nodes.find(node => node.name === name) };
  };
})();
