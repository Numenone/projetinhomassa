# projetinhomassa — Classificador de Regiões de LoL via Splash Art

CNN que classifica splash arts de League of Legends nas 13 regiões de Runeterra.

## Stack
- PyTorch + torchvision
- Backbones: ResNet18 (default) ou ConvNeXt-Tiny
- Treino com MixUp, EMA, TTA, WeightedRandomSampler, split estratificado
- Early stopping com paciência configurável

## Estrutura
- `aula9_ia_cnn_api.py` — pipeline completo (model + data + train + main)
- `scrape_splashes.py` — baixa splashes base, loading screens e arte legacy (VGU) por região
- `splasharts/` — dataset organizado por região (13 pastas)

## Como rodar

```
pip install torch torchvision matplotlib pillow
python scrape_splashes.py   # baixa dataset (~460 imgs, idempotente)
python aula9_ia_cnn_api.py  # treina e mostra previsões
```

## Configuração

Em `CONFIG` no `aula9_ia_cnn_api.py`:

- `backbone`: `"resnet18"` ou `"convnext_tiny"`
- `image_size`: 192 (rápido) ou 224 (padrão)
- `mixup_alpha`: 0.2 (canônico), 0 desliga
- `ema_decay`: 0.999
- `tta`: True/False
- `device`: auto-detecta CUDA

## Regiões

bandle-city, bilgewater, demacia, freljord, ionia, ixtal, mount-targon, noxus, piltover, shadow-isles, shurima, void, zaun
