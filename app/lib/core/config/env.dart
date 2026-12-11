/// Configurações de ambiente injetadas em tempo de compilação via `--dart-define`.
class AppEnv {
  AppEnv._();

  static const String apiBaseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://localhost:8000',
  );

  static const String supabaseUrl = String.fromEnvironment(
    'SUPABASE_URL',
    defaultValue: 'https://zkjozhwmphvpcysfopps.supabase.co',
  );
}
