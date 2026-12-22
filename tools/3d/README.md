# Мастерская 3D-версии

Скрипты, которыми собраны папка `assets` и `index.html`.

- `roster.py`, `chars.py`, `mhlib.py`: бойцы. `python3 make.py iskra batka` собирает модели, `pack.mjs` сжимает их в GLB.
- `anim.py`: движения из CMU Mocap в `anim.json`.
- `tex.py`, `floors.py`: ткани, волосы, глаза и полы арен.
- `kk3d.js`, `rt.js`: движок. `npx esbuild rt.js --bundle --format=iife --global-name=G3 --minify --outfile=build/kk3d.js`.
- `faces.py`, `skins.py`, `crowd.py`: портреты, иконки вещей, силуэты толпы.
- `ui/build.py`: вклеивает мост `bridge.js`, интерфейс `ui/ui.js`, стили и переводы в `index.html`.

Исходники MakeHuman (CC0) и BVH из CMU Mocap в репозиторий не входят.
