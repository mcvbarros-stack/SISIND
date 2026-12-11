import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../modules/cadastro/presentation/pages/aldeias_page.dart';
import '../../modules/cadastro/presentation/pages/etnias_page.dart';
import '../../modules/cadastro/presentation/pages/home_page.dart';
import '../../modules/cadastro/presentation/pages/instituicoes_page.dart';
import '../../modules/cadastro/presentation/pages/migracoes_page.dart';
import '../../modules/cadastro/presentation/pages/pessoa_form_page.dart';
import '../../modules/cadastro/presentation/pages/pessoas_page.dart';
import '../../modules/cadastro/presentation/pages/terras_indigenas_page.dart';
import '../auth/auth_provider.dart';
import '../auth/login_page.dart';
import '../auth/usuarios_admin_page.dart';

final appRouterProvider = Provider<GoRouter>((ref) {
  final auth = ref.watch(authProvider);
  final isAuthenticated = auth.isAuthenticated;

  return GoRouter(
    initialLocation: isAuthenticated ? '/' : '/login',
    redirect: (context, state) {
      final naTelaLogin = state.matchedLocation == '/login';
      if (!isAuthenticated && !naTelaLogin) {
        return '/login';
      }
      if (isAuthenticated && naTelaLogin) {
        return '/';
      }
      if (state.matchedLocation.startsWith('/admin') &&
          !auth.hasPermission('admin:users')) {
        return '/';
      }
      return null;
    },
    routes: [
      GoRoute(
        path: '/login',
        name: 'login',
        builder: (context, state) => const LoginPage(),
      ),
      GoRoute(
        path: '/',
        name: 'home',
        builder: (context, state) => const HomePage(),
      ),
      GoRoute(
        path: '/cadastro/etnias',
        name: 'etnias',
        builder: (context, state) => const EtniasPage(),
      ),
      GoRoute(
        path: '/cadastro/pessoas',
        name: 'pessoas',
        builder: (context, state) => const PessoasPage(),
      ),
      GoRoute(
        path: '/cadastro/pessoas/novo',
        name: 'nova_pessoa',
        builder: (context, state) => const PessoaFormPage(),
      ),
      GoRoute(
        path: '/cadastro/terras-indigenas',
        name: 'terras_indigenas',
        builder: (context, state) => const TerrasIndigenasPage(),
      ),
      GoRoute(
        path: '/cadastro/aldeias',
        name: 'aldeias',
        builder: (context, state) => const AldeiasPage(),
      ),
      GoRoute(
        path: '/cadastro/instituicoes',
        name: 'instituicoes',
        builder: (context, state) => const InstituicoesPage(),
      ),
      GoRoute(
        path: '/cadastro/migracoes',
        name: 'migracoes',
        builder: (context, state) => const MigracoesPage(),
      ),
      GoRoute(
        path: '/admin/usuarios',
        name: 'admin_usuarios',
        builder: (context, state) => const UsuariosAdminPage(),
      ),
    ],
  );
});
