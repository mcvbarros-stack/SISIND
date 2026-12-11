// ignore: deprecated_member_use
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'admin_models.dart';
import 'admin_repository.dart';
import 'auth_provider.dart';

class UsuariosAdminPage extends ConsumerStatefulWidget {
  const UsuariosAdminPage({super.key});

  @override
  ConsumerState<UsuariosAdminPage> createState() => _UsuariosAdminPageState();
}

class _UsuariosAdminPageState extends ConsumerState<UsuariosAdminPage> {
  String _busca = '';
  String? _perfilFiltro;
  bool? _ativoFiltro;
  bool _carregando = true;
  String? _erro;
  List<UsuarioAdminModel> _usuarios = const [];
  CatalogoPerfisModel? _catalogo;

  static const _labelsPerfil = <String, String>{
    'admin': 'Administrador',
    'gestor': 'Gestor',
    'tecnico_campo': 'Técnico de Campo',
    'escritorio': 'Escritório',
    'saude_restrito': 'Saúde (Acesso Restrito)',
  };

  String _labelPerfil(String perfil) => _labelsPerfil[perfil] ?? perfil;

  @override
  void initState() {
    super.initState();
    _carregarTudo();
  }

  Future<void> _carregarTudo() async {
    setState(() {
      _carregando = true;
      _erro = null;
    });
    try {
      final repo = ref.read(adminRepositoryProvider);
      final results = await Future.wait([
        repo.listarUsuarios(
          busca: _busca,
          perfil: _perfilFiltro,
          ativo: _ativoFiltro,
        ),
        repo.obterCatalogoPerfis(),
      ]);
      if (!mounted) return;
      setState(() {
        _usuarios = results[0] as List<UsuarioAdminModel>;
        _catalogo = results[1] as CatalogoPerfisModel;
        _carregando = false;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _erro = e.toString();
        _carregando = false;
      });
    }
  }

  Future<void> _abrirFormulario({UsuarioAdminModel? existente}) async {
    final catalogo = _catalogo;
    if (catalogo == null) return;

    final formKey = GlobalKey<FormState>();
    final nomeCtrl = TextEditingController(text: existente?.nome ?? '');
    final emailCtrl = TextEditingController(text: existente?.email ?? '');
    final senhaCtrl = TextEditingController();

    String perfil = existente?.perfil ?? 'tecnico_campo';
    final selecionadas = <String>{
      ...(existente != null
          ? existente.permissoes
          : (catalogo.permissoesPadraoPorPerfil[perfil] ?? const [])),
    };

    final modulos = <String, List<PermissaoCatalogoModel>>{};
    for (final perm in catalogo.permissoesCatalogo) {
      modulos.putIfAbsent(perm.modulo, () => <PermissaoCatalogoModel>[]).add(perm);
    }

    final salvou = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setDialogState) => AlertDialog(
          title: Text(existente == null ? 'Novo Usuário' : 'Editar Usuário e Permissões'),
          content: SizedBox(
            width: 600,
            child: Form(
              key: formKey,
              child: SingleChildScrollView(
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    TextFormField(
                      controller: nomeCtrl,
                      decoration: const InputDecoration(labelText: 'Nome completo *'),
                      validator: (v) =>
                          (v == null || v.trim().length < 2) ? 'Informe o nome' : null,
                    ),
                    const SizedBox(height: 10),
                    TextFormField(
                      controller: emailCtrl,
                      keyboardType: TextInputType.emailAddress,
                      decoration: const InputDecoration(labelText: 'E-mail institucional *'),
                      validator: (v) => (v == null || !v.contains('@'))
                          ? 'Informe um e-mail válido'
                          : null,
                    ),
                    if (existente == null) ...[
                      const SizedBox(height: 10),
                      TextFormField(
                        controller: senhaCtrl,
                        obscureText: true,
                        decoration: const InputDecoration(
                          labelText: 'Senha inicial * (mínimo 8 caracteres)',
                        ),
                        validator: (v) => (v == null || v.length < 8)
                            ? 'A senha deve ter ao menos 8 caracteres'
                            : null,
                      ),
                    ],
                    const SizedBox(height: 10),
                    DropdownButtonFormField<String>(
                      initialValue: perfil,
                      decoration: const InputDecoration(labelText: 'Perfil de Acesso *'),
                      items: catalogo.perfis
                          .map(
                            (p) => DropdownMenuItem<String>(
                              value: p,
                              child: Text(_labelPerfil(p)),
                            ),
                          )
                          .toList(),
                      onChanged: (v) {
                        if (v == null) return;
                        setDialogState(() {
                          perfil = v;
                          selecionadas
                            ..clear()
                            ..addAll(catalogo.permissoesPadraoPorPerfil[v] ?? const []);
                        });
                      },
                    ),
                    const SizedBox(height: 14),
                    Text(
                      'Permissões granulares por módulo (LGPD / menor privilégio):',
                      style: Theme.of(ctx).textTheme.labelLarge,
                    ),
                    const SizedBox(height: 8),
                    ...modulos.entries.map(
                      (entry) => Padding(
                        padding: const EdgeInsets.only(bottom: 10),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              entry.key,
                              style: Theme.of(ctx).textTheme.bodySmall,
                            ),
                            const SizedBox(height: 4),
                            Wrap(
                              spacing: 6,
                              runSpacing: 6,
                              children: entry.value.map((perm) {
                                final marcado = selecionadas.contains(perm.codigo);
                                return FilterChip(
                                  label: Text(perm.codigo),
                                  tooltip: perm.descricao,
                                  selected: marcado,
                                  onSelected: (v) => setDialogState(() {
                                    if (v) {
                                      selecionadas.add(perm.codigo);
                                    } else {
                                      selecionadas.remove(perm.codigo);
                                    }
                                  }),
                                );
                              }).toList(),
                            ),
                          ],
                        ),
                      ),
                    ),
                  ],
                ),
              ),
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
                final repo = ref.read(adminRepositoryProvider);
                try {
                  if (existente == null) {
                    await repo.criarUsuario({
                      'nome': nomeCtrl.text.trim(),
                      'email': emailCtrl.text.trim().toLowerCase(),
                      'senha': senhaCtrl.text,
                      'perfil': perfil,
                      'permissoes': selecionadas.toList(),
                    });
                  } else {
                    await repo.atualizarUsuario(existente.id, {
                      'nome': nomeCtrl.text.trim(),
                      'email': emailCtrl.text.trim().toLowerCase(),
                      'perfil': perfil,
                      'permissoes': selecionadas.toList(),
                    });
                  }
                  if (ctx.mounted) Navigator.of(ctx).pop(true);
                } catch (e) {
                  if (!ctx.mounted) return;
                  ScaffoldMessenger.of(ctx).showSnackBar(
                    SnackBar(content: Text('Erro ao salvar usuário: $e')),
                  );
                }
              },
              child: const Text('Salvar'),
            ),
          ],
        ),
      ),
    );

    if (salvou == true) {
      await _carregarTudo();
    }
  }

  Future<void> _alterarStatus(UsuarioAdminModel usuario, bool novoStatus) async {
    try {
      await ref.read(adminRepositoryProvider).alterarStatusUsuario(usuario.id, novoStatus);
      await _carregarTudo();
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Erro ao alterar status: $e')),
      );
    }
  }

  Future<void> _redefinirSenha(UsuarioAdminModel usuario) async {
    final formKey = GlobalKey<FormState>();
    final senhaCtrl = TextEditingController();

    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text('Redefinir Senha — ${usuario.nome}'),
        content: Form(
          key: formKey,
          child: TextFormField(
            controller: senhaCtrl,
            obscureText: true,
            decoration: const InputDecoration(
              labelText: 'Nova senha (mínimo 8 caracteres)',
            ),
            validator: (v) =>
                (v == null || v.length < 8) ? 'Informe ao menos 8 caracteres' : null,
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
                await ref
                    .read(adminRepositoryProvider)
                    .redefinirSenhaUsuario(usuario.id, senhaCtrl.text);
                if (ctx.mounted) Navigator.of(ctx).pop(true);
              } catch (e) {
                if (!ctx.mounted) return;
                ScaffoldMessenger.of(ctx).showSnackBar(
                  SnackBar(content: Text('Erro ao redefinir senha: $e')),
                );
              }
            },
            child: const Text('Redefinir'),
          ),
        ],
      ),
    );

    if (ok == true && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Senha redefinida com sucesso (auditado).')),
      );
    }
  }

  Future<void> _excluir(UsuarioAdminModel usuario) async {
    final confirmar = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Excluir Usuário'),
        content: Text('Deseja desativar e excluir "${usuario.nome}" (${usuario.email})?'),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(ctx).pop(false),
            child: const Text('Cancelar'),
          ),
          FilledButton(
            onPressed: () => Navigator.of(ctx).pop(true),
            child: const Text('Excluir'),
          ),
        ],
      ),
    );
    if (confirmar != true) return;
    try {
      await ref.read(adminRepositoryProvider).excluirUsuario(usuario.id);
      await _carregarTudo();
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Erro ao excluir usuário: $e')),
      );
    }
  }

  Future<void> _abrirAuditoria() async {
    List<AuditoriaItemModel> eventos = const [];
    bool carregando = true;
    String? erro;

    await showDialog<void>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setDialogState) {
          if (carregando && erro == null && eventos.isEmpty) {
            Future.microtask(() async {
              try {
                final lista = await ref.read(adminRepositoryProvider).listarAuditoria();
                setDialogState(() {
                  eventos = lista;
                  carregando = false;
                });
              } catch (e) {
                setDialogState(() {
                  erro = e.toString();
                  carregando = false;
                });
              }
            });
          }
          return AlertDialog(
            title: const Text('Trilha de Auditoria Recente'),
            content: SizedBox(
              width: 620,
              height: 380,
              child: carregando
                  ? const Center(child: CircularProgressIndicator())
                  : erro != null
                      ? Center(child: Text('Erro: $erro'))
                      : eventos.isEmpty
                          ? const Center(child: Text('Nenhum evento auditado ainda.'))
                          : ListView.separated(
                              itemCount: eventos.length,
                              separatorBuilder: (_, _) => const Divider(height: 1),
                              itemBuilder: (context, idx) {
                                final ev = eventos[idx];
                                return ListTile(
                                  dense: true,
                                  title: Text(
                                    '${ev.acao} • ${ev.schemaNome}.${ev.tabelaNome}',
                                  ),
                                  subtitle: Text(
                                    [
                                      ev.criadoEm,
                                      if (ev.ipOrigem != null) 'IP: ${ev.ipOrigem}',
                                    ].join(' • '),
                                  ),
                                );
                              },
                            ),
            ),
            actions: [
              TextButton(
                onPressed: () => Navigator.of(ctx).pop(),
                child: const Text('Fechar'),
              ),
            ],
          );
        },
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final auth = ref.watch(authProvider);
    final perfis = _catalogo?.perfis ?? _labelsPerfil.keys.toList();

    return Scaffold(
      appBar: AppBar(
        title: const Text('Gestão de Usuários e Perfis (Admin)'),
        actions: [
          if (auth.hasPermission('auditoria:read'))
            TextButton.icon(
              onPressed: _abrirAuditoria,
              icon: const Icon(Icons.fact_check_outlined),
              label: const Text('Auditoria'),
            ),
          IconButton(
            tooltip: 'Atualizar',
            icon: const Icon(Icons.refresh),
            onPressed: _carregarTudo,
          ),
        ],
      ),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: _catalogo == null ? null : () => _abrirFormulario(),
        icon: const Icon(Icons.person_add_outlined),
        label: const Text('Novo Usuário'),
      ),
      body: Column(
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
            child: Row(
              children: [
                Expanded(
                  flex: 2,
                  child: TextField(
                    decoration: const InputDecoration(
                      labelText: 'Buscar por nome ou e-mail',
                      prefixIcon: Icon(Icons.search),
                    ),
                    onChanged: (v) {
                      _busca = v;
                      _carregarTudo();
                    },
                  ),
                ),
                const SizedBox(width: 10),
                Expanded(
                  child: DropdownButtonFormField<String?>(
                    initialValue: _perfilFiltro,
                    decoration: const InputDecoration(labelText: 'Perfil'),
                    items: [
                      const DropdownMenuItem<String?>(value: null, child: Text('Todos')),
                      ...perfis.map(
                        (p) => DropdownMenuItem<String?>(
                          value: p,
                          child: Text(_labelPerfil(p), overflow: TextOverflow.ellipsis),
                        ),
                      ),
                    ],
                    onChanged: (v) {
                      _perfilFiltro = v;
                      _carregarTudo();
                    },
                  ),
                ),
                const SizedBox(width: 10),
                Expanded(
                  child: DropdownButtonFormField<bool?>(
                    initialValue: _ativoFiltro,
                    decoration: const InputDecoration(labelText: 'Status'),
                    items: const [
                      DropdownMenuItem<bool?>(value: null, child: Text('Todos')),
                      DropdownMenuItem<bool?>(value: true, child: Text('Ativos')),
                      DropdownMenuItem<bool?>(value: false, child: Text('Inativos')),
                    ],
                    onChanged: (v) {
                      _ativoFiltro = v;
                      _carregarTudo();
                    },
                  ),
                ),
              ],
            ),
          ),
          Expanded(
            child: _carregando
                ? const Center(child: CircularProgressIndicator())
                : _erro != null
                    ? Center(
                        child: Padding(
                          padding: const EdgeInsets.all(16),
                          child: Text('Erro ao carregar usuários: $_erro'),
                        ),
                      )
                    : _usuarios.isEmpty
                        ? const Center(child: Text('Nenhum usuário encontrado.'))
                        : ListView.separated(
                            itemCount: _usuarios.length,
                            separatorBuilder: (_, _) => const Divider(height: 1),
                            itemBuilder: (context, index) {
                              final u = _usuarios[index];
                              final ehProprio = auth.userId != null && auth.userId == u.id;
                              return ListTile(
                                leading: Icon(
                                  u.ativo ? Icons.verified_user_outlined : Icons.block_outlined,
                                ),
                                title: Text(
                                  ehProprio ? '${u.nome} (você)' : u.nome,
                                ),
                                subtitle: Text(
                                  '${u.email} • ${_labelPerfil(u.perfil)} • '
                                  '${u.ativo ? "Ativo" : "Inativo"} • '
                                  '${u.permissoes.length} permissões',
                                ),
                                trailing: Row(
                                  mainAxisSize: MainAxisSize.min,
                                  children: [
                                    Switch(
                                      value: u.ativo,
                                      onChanged: ehProprio
                                          ? null
                                          : (v) => _alterarStatus(u, v),
                                    ),
                                    IconButton(
                                      tooltip: 'Redefinir senha',
                                      icon: const Icon(Icons.key_outlined),
                                      onPressed: () => _redefinirSenha(u),
                                    ),
                                    IconButton(
                                      tooltip: 'Editar perfil e permissões',
                                      icon: const Icon(Icons.edit_outlined),
                                      onPressed: () => _abrirFormulario(existente: u),
                                    ),
                                    IconButton(
                                      tooltip: 'Excluir',
                                      icon: const Icon(Icons.delete_outline),
                                      onPressed: ehProprio ? null : () => _excluir(u),
                                    ),
                                  ],
                                ),
                              );
                            },
                          ),
          ),
        ],
      ),
    );
  }
}
