// ignore: deprecated_member_use
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/auth/auth_provider.dart';

class HomePage extends ConsumerWidget {
  const HomePage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final auth = ref.watch(authProvider);

    return Scaffold(
      appBar: AppBar(
        title: const Text('SISIND — Acompanhamento Indígena'),
        actions: [
          if (auth.userEmail != null)
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 8),
              child: Center(
                child: Chip(
                  avatar: const Icon(Icons.verified_user_outlined, size: 16),
                  label: Text('${auth.perfil ?? ''} • ${auth.userEmail}'),
                ),
              ),
            ),
          IconButton(
            tooltip: 'Sair',
            icon: const Icon(Icons.logout),
            onPressed: () {
              ref.read(authProvider.notifier).signOut();
              context.go('/login');
            },
          ),
        ],
      ),
      body: Padding(
        padding: const EdgeInsets.all(20),
        child: ListView(
          children: [
            Card(
              child: ListTile(
                leading: const Icon(Icons.people_outline),
                title: const Text('Pessoas — Cadastro, Busca e CSV'),
                subtitle: const Text(
                  'Busca tolerante a grafia, alerta de duplicidade, histórico de residência e lote CSV',
                ),
                trailing: const Icon(Icons.chevron_right),
                onTap: () => context.go('/cadastro/pessoas'),
              ),
            ),
            const SizedBox(height: 12),
            Card(
              child: ListTile(
                leading: const Icon(Icons.map_outlined),
                title: const Text('Terras Indígenas'),
                subtitle: const Text(
                  'CRUD completo com códigos FUNAI/IBGE, múltiplos municípios/estados e observações',
                ),
                trailing: const Icon(Icons.chevron_right),
                onTap: () => context.go('/cadastro/terras-indigenas'),
              ),
            ),
            const SizedBox(height: 12),
            Card(
              child: ListTile(
                leading: const Icon(Icons.location_on_outlined),
                title: const Text('Aldeias e Comunidades'),
                subtitle: const Text(
                  'CRUD completo com códigos FUNAI/IBGE, GPS (PostGIS), DSEI e vínculo territorial',
                ),
                trailing: const Icon(Icons.chevron_right),
                onTap: () => context.go('/cadastro/aldeias'),
              ),
            ),
            const SizedBox(height: 12),
            Card(
              child: ListTile(
                leading: const Icon(Icons.groups_outlined),
                title: const Text('Etnias e Povos Indígenas'),
                subtitle: const Text(
                  'CRUD completo baseado no Apêndice 1 do IBGE (FUNAI, IBGE, tronco e família linguística)',
                ),
                trailing: const Icon(Icons.chevron_right),
                onTap: () => context.go('/cadastro/etnias'),
              ),
            ),
            const SizedBox(height: 12),
            Card(
              child: ListTile(
                leading: const Icon(Icons.apartment_outlined),
                title: const Text('Instituições e Rede de Apoio'),
                subtitle: const Text(
                  'Escolas (INEP), UBS (CNES), DSEI/Polos Base, ONGs e abrigos com geolocalização',
                ),
                trailing: const Icon(Icons.chevron_right),
                onTap: () => context.go('/cadastro/instituicoes'),
              ),
            ),
            const SizedBox(height: 12),
            Card(
              child: ListTile(
                leading: const Icon(Icons.travel_explore_outlined),
                title: const Text('Migração Indígena'),
                subtitle: const Text(
                  'Acompanhamento de povos transfronteiriços e imigrantes (CRNM, protocolo, abrigos)',
                ),
                trailing: const Icon(Icons.chevron_right),
                onTap: () => context.go('/cadastro/migracoes'),
              ),
            ),
            const SizedBox(height: 12),
            const Card(
              child: ListTile(
                leading: Icon(Icons.satellite_alt_outlined),
                title: Text('Modo de Operação: Online-first (Starlink)'),
                subtitle: Text(
                  'Dados sincronizados diretamente com a API central, sem armazenamento offline local.',
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
