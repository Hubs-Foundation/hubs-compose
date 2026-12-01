# Console da sala jppNfDz

**29 de novembro de 2026.** Sala [jppNfDz](https://hubs.local:4000/jppNfDz). Cena carregada de `https://hubs.local:4000/files/2ec280fd-e70d-49a4-9433-99d1868b7594.glb`. Carga inicial da cena: 7437 ms. Bundle do cliente já com a correção do `HubsTextureLoader`.

## Prioridade

A linha em curso é textura e UV. O aviso `Texture marked for update but no image data found` não aparece mais neste console.

1. **UV set ignorado no `map`.** Corrigido e publicado. A sala `jppNfDz` passou da cena `mpVQPe6` para `MacQUPS`, modelo `4a40cfdf-8d62-486b-9477-365d52b51555`. O arquivo é `docs/insumos/xepa-objectos-pista-uv0.glb`, SHA-256 `206bcce99e5894020f7c554b89e67f54c6f65c7e90f2bdb991f81264c86e2ed8`. O UV 0 de `Mesh_156.001`, `Plane.001`, `Circle.028`, `Plane.021` e `Plane.029` agora aponta para o UV 1, e o `texCoord` `-1` das soleiras `V13_Soleira_*` foi removido. Recarregar a sala deve eliminar os três avisos de UV set.
2. **Service worker e certificado.** `hub.service.js` falha com erro de SSL. O registro do worker não sobe. Fica fora da linha de UV.
3. **Ruído de schema do A-Frame.** `media-loader`, `media-video`, `media-image`, `environment-settings`, `pen`, `billboard` (`onlyY`) e `href` em `media-image`. Não mudam a cena publicada.
4. **Informativo.** CSP de script inline, webpack, versões, bitECS, tema `undefined`, animações de mão `allOpen`, WebRTC e microfone. Nada a corrigir neste passo.

## Log

```
Executing inline script violates the following Content Security Policy directive 'script-src 'sha256-cwdAc6Fx59A7bdRYok5gfmF9YnhcfmO3Pl3MJCjba4c=' 'sha256-83x1TsaHy2vF2GvaVs7u6FBDAPGQ6BIjtQE9No3HgX0=' 'self' blob: 'sha256-/S6PM16MxkmUT7zJN2lkEKFgvXR7yL4Z8PCrRrFu4Q8=' 'sha256-MIpWPgYj31kCgSUFc0UwHGQrV87W6N5ozotqfxxQG0w=' 'sha256-ViVvpb0oYlPAp7R8ZLxlNI6rsf7E7oz8l1SgCIXgMvM=' 'sha256-buF6N8Z4p2PuaaeRUjm7mxBpPNf4XlCT9Fep83YabbM=' 'sha256-foB3G7vO68Ot8wctsG3OKBQ84ADKVinlnTg9/s93Ycs=' 'sha256-g0j42v3Wo/ohUAMR/t0EuObDSEkx1rZ3lv45fUaNmYs=' 'sha256-hsbRcgUBASABDq7qVGVTpbnWq/ns7B+ToTctZFJXYi8=' 'sha256-HdoAyVHHhir7+8DfZLbxtfYc9gLaWgaL6GwPs6mic0k=' 'unsafe-eval' https://aframe.io https://cdn.jsdelivr.net/docsearch.js/1/docsearch.min.js https://s.ytimg.com https://ssl.google-analytics.com https://www.google-analytics.com https://www.youtube.com https://hubs-assets.local https://localhost:4000 https://localhost:8080 https://hubs.local:4000 https://hubs.local:8080 https://hubs.local:3000 https://hubs.local:8989 https://hubs.local:9090 https://hubs-proxy.local:4000 https://assets-prod.reticulum.io.invalid https://asset-bundles-dev.reticulum.io.invalid https://asset-bundles-prod.reticulum.io.invalid https://hubs.local:4000'. Either the 'unsafe-inline' keyword, a hash ('sha256-1OX1cqGDXGZOzQijoLpHf88OwS4EEX61lCMqICZfrGQ='), or a nonce ('nonce-...') is required to enable inline execution. The action has been blocked.
webxr-polyfill-8e52267942633a6ab59c.js:9822 [webpack-dev-server] Server started: Hot Module Replacement disabled, Live Reloading disabled, Progress disabled, Overlay enabled.
bootstrap:19 [webpack-dev-server] Server started: Hot Module Replacement disabled, Live Reloading disabled, Progress disabled, Overlay enabled.
bootstrap:19 [webpack-dev-server] Server started: Hot Module Replacement disabled, Live Reloading disabled, Progress disabled, Overlay enabled.
bootstrap:19 A-Frame Version: https://github.com/Hubs-Foundation/aframe
bootstrap:19 three Version: https://github.com/Hubs-Foundation/three.js
bit-components.js:4 👾 bitECS - resizing all data stores from 100000 to 10000
gltf-model-plus.js:1024 Loading model https://hubs.local:8080/assets/models/LoadingObject_Atom-be9548cf39e6a9f498ea..glb
gltf-model-plus.js:1024 Loading model https://hubs.local:8080/assets/camera_tool-3e037f329d63a7f9013d..glb
3media-loader.js:42 core:schema:warn Default value `null` does not match type `string` in component `media-loader`
3media-video.js:57 core:schema:warn Default value `null` does not match type `string` in component `media-video`
media-image.js:15 core:schema:warn Default value `undefined` does not match type `string` in component `media-image`
camera-focus-button.js:6 core:schema:warn Default value `null` does not match type `string` in component `camera-focus-button`
emit-scene-event-on-remove.js:1 core:schema:warn Default value `null` does not match type `string` in component `emit-scene-event-on-remove`
video-texture-target.js:14 core:schema:warn Default value `1280,720` does not match type `vec2` in component `video-texture-source`
environment-system.js:307 core:schema:warn Default value `undefined` does not match type `color` in component `environment-settings`
environment-system.js:307 core:schema:warn Default value `null` does not match type `string` in component `environment-settings`
environment-system.js:307 core:schema:warn Default value `[object Object]` does not match type `color` in component `environment-settings`
pen.js:72 core:schema:warn Default value `[object Object]` does not match type `string` in component `pen`
3pen-laser.js:8 core:schema:warn Default value `[object Object]` does not match type `string` in component `pen-laser`
hub.js:16 App version: Custom client or local client (undeploy custom client to run build undefined)
gltf-model-plus.js:1024 Loading model https://hubs.local:8080/assets/models/spawn-point-7766815ef106614477e6..glb
store.js:298 Theme updated to:  undefined
userinput.js:331 Using Non-VR bindings.
gltf-model-plus.js:1024 Loading model https://hubs.local:8080/assets/models/LoadingObject_Atom-be9548cf39e6a9f498ea..glb
audio-system.js:291 AudioContext state changed to running
gltf-model-plus.js:1024 Loading model https://hubs.local:8080/assets/models/spawn-point-7766815ef106614477e6..glb
store.js:298 Theme updated to:  undefined
store.js:298 Theme updated to:  undefined
hub.js:828 Hub ID: jppNfDz
scene-entry-manager.js:141 Scene already loaded so callback invoked directly
scene-entry-manager.js:52 Scene is loaded so setting up controllers
hub.js:1077 Reticulum @ hubs.local: v1.0.0 on
phoenix-utils.js:142 Phoenix Socket URL: wss://hubs.local:4000
phoenix-utils.js:156 [Violation] Permissions policy violation: unload is not allowed in this document.
constructor @ phoenix.js:788
connectToReticulum @ phoenix-utils.js:156
await in connectToReticulum
(anonymous) @ hub.js:1152
An SSL certificate error occurred when fetching the script.
installHook.js:1 Service worker registration failed SecurityError: Failed to register a ServiceWorker for scope ('https://hubs.local:4000/') with script ('https://hubs.local:4000/hub.service.js'): An SSL certificate error occurred when fetching the script.
overrideMethod @ installHook.js:1
(anonymous) @ subscriptions.js:53
(anonymous) @ subscriptions.js:34
Promise.catch
register @ subscriptions.js:34
(anonymous) @ hub.js:843
hub.js:638 Dialog host: hubs.local:4443
hub.js:748 Page is not embedded so environment initialization will start immediately
hub.js:708 Loading environment and connecting to dialog servers
hub.js:478 Updating environment for hub
hub.js:497 Scene URL: https://hubs.local:4000/files/2ec280fd-e70d-49a4-9433-99d1868b7594.glb
gltf-model-plus.js:1024 Loading model https://hubs.local:4000/files/2ec280fd-e70d-49a4-9433-99d1868b7594.glb
gltf-model-plus.js:1024 Loading model https://hubs.local:4000/jppNfDz/objects.gltf
browser.js:111 core:schema:warn Unknown property `onlyY` for component/system `billboard`.
gltf-model-plus.js:1024 Loading model https://hubs.local:8080/assets/models/xepa-neon-b8544eb94efd5b06f96c..glb
installHook.js:1 THREE.GLTFLoader: Custom UV set 1 for texture map not yet supported.
installHook.js:1 THREE.GLTFLoader: Custom UV set -1 for texture map not yet supported.
installHook.js:1 THREE.GLTFLoader: Custom UV set 1 for texture map not yet supported.
hub.js:510 Scene file initial load took 7437ms
wall-blockers.js:150 Wall blockers: 12341
physics-utils.js:62 traverseMeshesAndAddShapes
physics-utils.js:67 collision not found in scene
physics-utils.js:108 adding mesh shape for all visible meshes
hub.js:1133 Environment scene has loaded
hub.js:350 Setting up lobby camera
media-loader.js:489 core:schema:warn Unknown property `href` for component/system `media-image`.
ui-root.js:482 UI root loading has finished
store.js:298 Theme updated to:  undefined
media-loader.js:489 core:schema:warn Unknown property `href` for component/system `media-image`.
2installHook.js:1 Avatar does not an 'allOpen' animation, disabling hand animations
browser.js:111 core:schema:warn Unknown property `onlyY` for component/system `billboard`.
installHook.js:1 enableChromeAEC: inboundPeerConnection state changed to checking
installHook.js:1 enableChromeAEC: outboundPeerConnection state changed to checking
installHook.js:1 enableChromeAEC: inboundPeerConnection state changed to connected
installHook.js:1 enableChromeAEC: outboundPeerConnection state changed to connected
store.js:298 Theme updated to:  undefined
media-devices-manager.js:226 Starting microphone sharing
media-devices-manager.js:294 Adding microphone media stream
media-devices-manager.js:199 Fetching media devices
store.js:298 Theme updated to:  undefined
media-devices-manager.js:253 Selected input device: Microfone (Realtek High Definition Audio)
```
