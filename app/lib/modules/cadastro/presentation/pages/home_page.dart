// ignore: deprecated_member_use
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/auth/admin_repository.dart';
import '../../../../core/auth/auth_provider.dart';

class HomePage extends ConsumerWidget {
  const HomePage({super.key});

  Future<void> _abrirAlterarPropriaSenha(
    BuildContext context,
    WidgetRef ref,
  ) async {
    final formKey = GlobalKey<FormState>();
    final atualCtrl = TextEditingController();
    final novaCtrl = TextEditingController();

    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Alterar Minha Senha'),
        content: Form(
          key: formKey,
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextFormField(
                controller: atualCtrl,
                obscureText: true,
                decoration: const InputDecoration(labelText: 'Senha atual *'),
                validator: (v) =>
                    (v == null || v.isEmpty) ? 'Informe a senha atual' : null,
              ),
              const SizedBox(height: 10),
              TextFormField(
                controller: novaCtrl,
                obscureText: true,
                decoration: const InputDecoration(
                  labelText: 'Nova senha * (mínimo 8 caracteres)',
                ),
                validator: (v) =>
                    (v == null || v.length < 8) ? 'Mínimo 8 caracteres' : null,
              ),
            ],
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(ctx).pop(false),
            child: const Text('Cancelar'),
          ),
          FilledButton(
            onPressed: () async {
              if (!(formKey.currentState?.validate() ?? false)) return;
              try {
                await ref.read(adminRepositoryProvider).alterarPropriaSenha(
                      senhaAtual: atualCtrl.text,
                      novaSenha: novaCtrl.text,
                    );
                if (ctx.mounted) Navigator.of(ctx).pop(true);
              } catch (e) {
                if (!ctx.mounted) return;
                ScaffoldMessenger.of(ctx).showSnackBar(
                  SnackBar(content: Text('Erro ao alterar senha: $e')),
                );
              }
            },
            child: const Text('Salvar'),
          ),
        ],
      ),
    );
    if (ok == true && context.mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Senha alterada com sucesso.')),
      );
    }
  }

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
            tooltip: 'Alterar senha',
            icon: const Icon(Icons.key_outlined),
            onPressed: () => _abrirAlterarPropriaSenha(context, ref),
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
            if (auth.hasPermission('admin:users')) ...[
              const SizedBox(height: 12),
              Card(
                child: ListTile(
                  leading: const Icon(Icons.admin_panel_settings_outlined),
                  title: const Text('Gestão de Usuários e Perfis (Admin)'),
                  subtitle: const Text(
                    'Usuários, perfis, permissões granulares por módulo e trilha de auditoria',
                  ),
                  trailing: const Icon(Icons.chevron_right),
                  onTap: () => context.go('/admin/usuarios'),
                ),
              ),
            ],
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
