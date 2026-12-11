import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:sisind_app/app.dart';
import 'package:sisind_app/core/auth/auth_provider.dart';

class _FakeAuthNotifier extends AuthNotifier {
  _FakeAuthNotifier({
    String perfil = 'admin',
    List<String> permissoes = const ['admin:users', 'cadastro:read', 'cadastro:write'],
  }) {
    setSession(
      token: 'test-token',
      userEmail: '$perfil@sisind.local',
      perfil: perfil,
      permissoes: permissoes,
    );
  }
}

void main() {
  testWidgets('Redireciona para tela de Login quando não autenticado', (
    WidgetTester tester,
  ) async {
    await tester.pumpWidget(
      const ProviderScope(
        child: SisindApp(),
      ),
    );
    await tester.pumpAndSettle();

    expect(find.text('SISIND'), findsOneWidget);
    expect(find.text('Entrar'), findsOneWidget);
  });

  testWidgets('Renderiza tela inicial completa para administrador', (
    WidgetTester tester,
  ) async {
    await tester.pumpWidget(
      ProviderScope(
        overrides: [
          authProvider.overrideWith((ref) => _FakeAuthNotifier()),
        ],
        child: const SisindApp(),
      ),
    );
    await tester.pumpAndSettle();

    expect(find.text('SISIND — Acompanhamento Indígena'), findsOneWidget);
    expect(find.text('Pessoas — Cadastro, Busca e CSV'), findsOneWidget);
    expect(find.text('Etnias e Povos Indígenas'), findsOneWidget);
    await tester.scrollUntilVisible(find.text('Instituições e Rede de Apoio'), 150);
    expect(find.text('Instituições e Rede de Apoio'), findsOneWidget);
    await tester.scrollUntilVisible(find.text('Migração Indígena'), 150);
    expect(find.text('Migração Indígena'), findsOneWidget);
    await tester.scrollUntilVisible(
      find.text('Gestão de Usuários e Perfis (Admin)'),
      150,
    );
    expect(find.text('Gestão de Usuários e Perfis (Admin)'), findsOneWidget);
  });

  testWidgets('Oculta Gestão de Usuários para técnico de campo', (
    WidgetTester tester,
  ) async {
    await tester.pumpWidget(
      ProviderScope(
        overrides: [
          authProvider.overrideWith(
            (ref) => _FakeAuthNotifier(
              perfil: 'tecnico_campo',
              permissoes: const ['cadastro:read', 'cadastro:write'],
            ),
          ),
        ],
        child: const SisindApp(),
      ),
    );
    await tester.pumpAndSettle();

    expect(find.text('Pessoas — Cadastro, Busca e CSV'), findsOneWidget);
    expect(find.text('Gestão de Usuários e Perfis (Admin)'), findsNothing);
  });
}
