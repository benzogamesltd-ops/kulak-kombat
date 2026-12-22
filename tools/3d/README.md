# Мастерская 3D-версии

Скрипты, которыми собраны папка `assets` и `index.html`.

- `roster.py`, `chars.py`, `mhlib.py`: бойцы. `python3 make.py iskra batka` собирает модели, `pack.mjs` сжимает их в GLB.
- `anim.py`: движения из CMU Mocap в `anim.json`.
- `tex.py`, `floors.py`: ткани, волосы, глаза и полы арен.
- `kk3d.js`, `rt.js`: движок. `npx esbuild rt.js --bundle --format=iife --global-name=G3 --minify --outfile=build/kk3d.js`.
- `photo.js`: фотофоны арен. Картинка ложится на пол в перспективе, свет, тени и отражения подстраиваются под неё. Таблица `PH` хранит настройки каждой арены.
- `bg_pack.py`, `items_cut.py`, `items_cut2.py`: сжатие фонов и вырезание предметов из листов.
- `faces.py`, `skins.py`, `crowd.py`: портреты, иконки вещей, силуэты толпы.
- `b.sh`: полная сборка одной командой.
- `ui/build.py`: вклеивает мост `bridge.js`, интерфейс `ui/ui.js`, стили и переводы в `index.html`.

Исходники MakeHuman (CC0) и BVH из CMU Mocap в репозиторий не входят.
