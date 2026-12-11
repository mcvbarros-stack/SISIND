// ignore: deprecated_member_use
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/auth/auth_provider.dart';
import '../../data/repositories/cadastro_repository.dart';
import '../../domain/entities/etnia.dart';

class EtniasPage extends ConsumerStatefulWidget {
  const EtniasPage({super.key});

  @override
  ConsumerState<EtniasPage> createState() => _EtniasPageState();
}

class _EtniasPageState extends ConsumerState<EtniasPage> {
  String _busca = '';
  String? _troncoFiltro;
  bool _carregando = true;
  String? _erro;
  List<Etnia> _itens = const [];

  static const _troncos = <String>[
    'Tupi',
    'Macro-Jê',
    'Famílias não classificadas em troncos',
    'Línguas isoladas',
    'Línguas crioulas',
    'Sem classificação linguística',
  ];

  @override
  void initState() {
    super.initState();
    _carregar();
  }

  Future<void> _carregar() async {
    setState(() {
      _carregando = true;
      _erro = null;
    });
    try {
      final repo = ref.read(cadastroRepositoryProvider);
      final lista = await repo.listarEtnias(
        busca: _busca,
        troncoLinguistico: _troncoFiltro,
      );
      if (!mounted) return;
      setState(() {
        _itens = lista;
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

  Future<void> _abrirFormulario({Etnia? existente}) async {
    final formKey = GlobalKey<FormState>();
    final nomeCtrl = TextEditingController(text: existente?.nome ?? '');
    final funaiCtrl = TextEditingController(text: existente?.codigoFunai ?? '');
    final ibgeCtrl = TextEditingController(text: existente?.codigoIbge ?? '');
    final seqCtrl = TextEditingController(text: existente?.sequencialIbge ?? '');
    final agrupCtrl = TextEditingController(text: existente?.agrupamentoIbge ?? '');
    final troncoCtrl = TextEditingController(text: existente?.troncoLinguistico ?? '');
    final familiaCtrl = TextEditingController(text: existente?.familiaLinguistica ?? '');
    final grafiasCtrl = TextEditingController(
      text: existente != null ? existente.grafiasAlternativas.join(', ') : '',
    );
    final obsCtrl = TextEditingController(text: existente?.observacoes ?? '');

    final salvou = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text(existente == null ? 'Nova Etnia' : 'Editar Etnia'),
        content: SizedBox(
          width: 560,
          child: Form(
            key: formKey,
            child: SingleChildScrollView(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  TextFormField(
                    controller: nomeCtrl,
                    decoration: const InputDecoration(labelText: 'Nome da Etnia / Povo *'),
                    validator: (v) =>
                        (v == null || v.trim().length < 2) ? 'Informe o nome da etnia' : null,
                  ),
                  const SizedBox(height: 10),
                  Row(
                    children: [
                      Expanded(
                        child: TextFormField(
                          controller: funaiCtrl,
                          decoration: const InputDecoration(labelText: 'Código FUNAI'),
                        ),
                      ),
                      const SizedBox(width: 10),
                      Expanded(
                        child: TextFormField(
                          controller: ibgeCtrl,
                          decoration: const InputDecoration(labelText: 'Código IBGE'),
                        ),
                      ),
                      const SizedBox(width: 10),
                      Expanded(
                        child: TextFormField(
                          controller: seqCtrl,
                          decoration: const InputDecoration(labelText: 'Seq. IBGE'),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 10),
                  TextFormField(
                    controller: agrupCtrl,
                    decoration: const InputDecoration(
                      labelText: 'Agrupamento IBGE (opcional, ex.: Guarani, Yanomami)',
                    ),
                  ),
                  const SizedBox(height: 10),
                  Row(
                    children: [
                      Expanded(
                        child: TextFormField(
                          controller: troncoCtrl,
                          decoration: const InputDecoration(
                            labelText: 'Tronco Linguístico',
                            hintText: 'Ex.: Tupi, Macro-Jê',
                          ),
                        ),
                      ),
                      const SizedBox(width: 10),
                      Expanded(
                        child: TextFormField(
                          controller: familiaCtrl,
                          decoration: const InputDecoration(
                            labelText: 'Família Linguística',
                            hintText: 'Ex.: Tupi-Guarani, Karib',
                          ),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 10),
                  TextFormField(
                    controller: grafiasCtrl,
                    decoration: const InputDecoration(
                      labelText: 'Grafias alternativas (separadas por vírgula)',
                    ),
                  ),
                  const SizedBox(height: 10),
                  TextFormField(
                    controller: obsCtrl,
                    maxLines: 3,
                    decoration: const InputDecoration(labelText: 'Observações'),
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
              final grafias = grafiasCtrl.text
                  .split(',')
                  .map((s) => s.trim())
                  .where((s) => s.isNotEmpty)
                  .toList();
              final payload = <String, dynamic>{
                'nome': nomeCtrl.text.trim(),
                'codigo_funai': funaiCtrl.text.trim().isEmpty ? null : funaiCtrl.text.trim(),
                'codigo_ibge': ibgeCtrl.text.trim().isEmpty ? null : ibgeCtrl.text.trim(),
                'sequencial_ibge': seqCtrl.text.trim().isEmpty ? null : seqCtrl.text.trim(),
                'agrupamento_ibge': agrupCtrl.text.trim().isEmpty ? null : agrupCtrl.text.trim(),
                'tronco_linguistico': troncoCtrl.text.trim().isEmpty ? null : troncoCtrl.text.trim(),
                'familia_linguistica': familiaCtrl.text.trim().isEmpty ? null : familiaCtrl.text.trim(),
                'grafias_alternativas': grafias,
                'observacoes': obsCtrl.text.trim().isEmpty ? null : obsCtrl.text.trim(),
              };

              final repo = ref.read(cadastroRepositoryProvider);
              try {
                if (existente == null) {
                  await repo.criarEtnia(payload);
                } else {
                  await repo.atualizarEtnia(existente.id, payload);
                }
                if (ctx.mounted) Navigator.of(ctx).pop(true);
              } catch (e) {
                if (!ctx.mounted) return;
                ScaffoldMessenger.of(ctx).showSnackBar(
                  SnackBar(content: Text('Erro ao salvar etnia: $e')),
                );
              }
            },
            child: const Text('Salvar'),
          ),
        ],
      ),
    );

    if (salvou == true) {
      await _carregar();
    }
  }

  Future<void> _excluir(Etnia etnia) async {
    final confirmar = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Excluir Etnia'),
        content: Text('Deseja realmente excluir "${etnia.nome}" (exclusão lógica)?'),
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
      await ref.read(cadastroRepositoryProvider).excluirEtnia(etnia.id);
      await _carregar();
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Erro ao excluir etnia: $e')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final podeEscrever = ref.watch(authProvider).hasPermission('cadastro:write');

    return Scaffold(
      appBar: AppBar(
        title: const Text('Etnias e Povos Indígenas'),
        actions: [
          IconButton(
            tooltip: 'Atualizar',
            icon: const Icon(Icons.refresh),
            onPressed: _carregar,
          ),
        ],
      ),
      floatingActionButton: podeEscrever
          ? FloatingActionButton.extended(
              onPressed: () => _abrirFormulario(),
              icon: const Icon(Icons.add),
              label: const Text('Nova Etnia'),
            )
          : null,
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
                      labelText: 'Buscar etnia (tolerante a acentos)',
                      prefixIcon: Icon(Icons.search),
                    ),
                    onChanged: (v) {
                      _busca = v;
                      _carregar();
                    },
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: DropdownButtonFormField<String?>(
                    initialValue: _troncoFiltro,
                    decoration: const InputDecoration(labelText: 'Tronco'),
                    items: [
                      const DropdownMenuItem<String?>(
                        value: null,
                        child: Text('Todos os troncos'),
                      ),
                      ..._troncos.map(
                        (t) => DropdownMenuItem<String?>(
                          value: t,
                          child: Text(t, overflow: TextOverflow.ellipsis),
                        ),
                      ),
                    ],
                    onChanged: (v) {
                      _troncoFiltro = v;
                      _carregar();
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
                          child: Text('Erro ao carregar etnias: $_erro'),
                        ),
                      )
                    : _itens.isEmpty
                        ? const Center(child: Text('Nenhuma etnia encontrada.'))
                        : ListView.separated(
                            itemCount: _itens.length,
                            separatorBuilder: (_, _) => const Divider(height: 1),
                            itemBuilder: (context, index) {
                              final etnia = _itens[index];
                              final detalhes = [
                                if (etnia.sequencialIbge != null)
                                  'Seq. IBGE: ${etnia.sequencialIbge}',
                                if (etnia.codigoIbge != null) 'IBGE: ${etnia.codigoIbge}',
                                if (etnia.codigoFunai != null) 'FUNAI: ${etnia.codigoFunai}',
                                if (etnia.troncoLinguistico != null)
                                  'Tronco: ${etnia.troncoLinguistico}',
                                if (etnia.familiaLinguistica != null)
                                  'Família: ${etnia.familiaLinguistica}',
                              ].join(' • ');
                              return ListTile(
                                title: Text(etnia.nome),
                                subtitle: detalhes.isNotEmpty ? Text(detalhes) : null,
                                trailing: podeEscrever
                                    ? Row(
                                        mainAxisSize: MainAxisSize.min,
                                        children: [
                                          IconButton(
                                            tooltip: 'Editar',
                                            icon: const Icon(Icons.edit_outlined),
                                            onPressed: () => _abrirFormulario(existente: etnia),
                                          ),
                                          IconButton(
                                            tooltip: 'Excluir',
                                            icon: const Icon(Icons.delete_outline),
                                            onPressed: () => _excluir(etnia),
                                          ),
                                        ],
                                      )
                                    : null,
                              );
                            },
                          ),
          ),
        ],
      ),
    );
  }
}
