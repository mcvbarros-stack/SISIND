# SISIND App (Flutter — Android + Web)

Aplicativo multiplataforma construído em **Flutter** com:
- **Estado**: `flutter_riverpod`
- **Navegação**: `go_router`
- **Rede**: `dio` (modo **online-first**, pois as equipes em campo contam com conectividade via Starlink — sem camada de sincronização offline/SQLite).

## Como gerar os arquivos nativos de plataforma (Android/Web)

Este esqueleto contém o código Dart (`lib/`, `test/`, `pubspec.yaml`). Quando o Flutter SDK estiver instalado na máquina, execute na pasta `app/` para criar os arquivos nativos (`android/`, `web/`):

```bash
cd app
flutter create --platforms=android,web .
flutter pub get
flutter run -d chrome --dart-define=API_BASE_URL=http://localhost:8000
```
