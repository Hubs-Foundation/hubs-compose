"""Exercita o painel do mapa em Chrome headless com o manifesto gerado."""
import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
UI = ROOT / 'services/hubs/src/utils'

TEST = """
const scene = new EventTarget();
let vr = false;
scene.is = name => name === 'entered' || (name === 'vr-mode' && vr);
scene.systems = { 'hubs-systems': { characterController: { avatarPOV: {
  object3D: { getWorldPosition: v => Object.assign(v, { x: 42, z: 84 }) }
} } } };
const node = { userData: { xepa_city_map: map }, worldToLocal: v => v };
globalThis.THREE = { Vector3: class {} };
const env = { traverse: callback => callback(node) };
const open = () => openXepaCityMap(scene);
const require = (value, description) => { if (!value) throw new Error(description); };

try {
  bindXepaCityMap(scene, env);
  const dialog = document.querySelector('dialog');
  const select = dialog.querySelector('select');
  require(select.options.length === 40, 'Cadastro incompleto');
  require(hasXepaCityMap(scene), 'Cadastro ausente do menu');
  vr = true;
  open();
  require(!dialog.open, 'Atalho capturado em VR');
  vr = false;
  open();
  require(dialog.open, 'A opção do menu não abriu o mapa');
  require(dialog.querySelector('.xepa-city-map__avatar').getAttribute('cx') === '42', 'Marcador ausente');
  select.value = 'R34';
  select.dispatchEvent(new Event('change'));
  require(dialog.querySelector('footer p').textContent.includes('R34'), 'Terreno sem detalhe');
  dialog.querySelector('.xepa-city-map__point').dispatchEvent(new MouseEvent('click'));
  require(select.value === 'XY 01', 'Ponto sem seleção');
  dialog.querySelector('header button').click();
  require(!dialog.open, 'O botão Fechar não fechou o mapa');
  open();
  scene.dispatchEvent(new Event('enter-vr'));
  require(!dialog.open, 'Mapa aberto ao entrar em VR');
  bindXepaCityMap(scene, { traverse: () => {} });
  require(!document.querySelector('dialog'), 'Mapa persistiu após trocar de cena');
  document.body.dataset.test = 'ok';
} catch (error) {
  document.body.dataset.test = error.message;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('map', type=Path)
    parser.add_argument('--chrome', type=Path, default=Path('C:/Program Files/Google/Chrome/Application/chrome.exe'))
    parser.add_argument('--extra-chrome-flag', action='append', default=[])
    args = parser.parse_args()
    source = (UI / 'xepa-city-map.js').read_text(encoding='utf-8').replace('import "./xepa-city-map.scss";', '')
    style = (UI / 'xepa-city-map.scss').read_text(encoding='utf-8-sig')
    data = args.map.read_text(encoding='utf-8').replace('<', '\\u003c')
    with TemporaryDirectory(prefix='xepa-mapa-', dir=ROOT) as folder:
        page = Path(folder) / 'mapa.html'
        page.write_text(f'<!doctype html><meta charset=utf-8><style>{style}</style><body><input>'
                        f'<script type=module>{source}\nconst map = {data};\n{TEST}</script>', encoding='utf-8')
        result = subprocess.run([
            str(args.chrome), '--headless=new', '--disable-gpu', '--no-first-run', '--disable-background-networking',
            *args.extra_chrome_flag,
            f'--user-data-dir={Path(folder) / "profile"}', '--dump-dom', page.as_uri()
        ], capture_output=True, encoding='utf-8', errors='replace', timeout=30)
        if 'data-test="ok"' not in result.stdout:
            if not result.stdout:
                raise RuntimeError(result.stderr.strip())
            raise RuntimeError(result.stdout.split('<script', 1)[0])
        print('Chrome: abertura do painel, seleção, posição do avatar, VR e descarte ao trocar de cena passaram.')


if __name__ == '__main__':
    main()
