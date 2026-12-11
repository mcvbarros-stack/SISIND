// ignore: deprecated_member_use
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../data/models/pais_model.dart';
import '../../data/models/terra_indigena_model.dart';
import '../../data/repositories/cadastro_repository.dart';

class TerrasIndigenasPage extends ConsumerStatefulWidget {
  const TerrasIndigenasPage({super.key});

  @override
  ConsumerState<TerrasIndigenasPage> createState() => _TerrasIndigenasPageState();
}

class _TerrasIndigenasPageState extends ConsumerState<TerrasIndigenasPage> {
  String _busca = '';
  bool _carregando = true;
  String? _erro;
  List<TerraIndigenaModel> _itens = const [];
  List<PaisModel> _paises = const [];
  List<RefResumoModel> _estados = const [];
  List<RefResumoModel> _municipios = const [];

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
      final repo = ref.read(cadastroRepositoryProvider);
      final results = await Future.wait([
        repo.listarTerrasIndigenas(busca: _busca),
        repo.listarPaises(),
        repo.listarEstados(),
        repo.listarMunicipios(),
      ]);
      if (!mounted) return;
      setState(() {
        _itens = results[0] as List<TerraIndigenaModel>;
        _paises = results[1] as List<PaisModel>;
        _estados = results[2] as List<RefResumoModel>;
        _municipios = results[3] as List<RefResumoModel>;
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

  Future<void> _abrirFormulario({TerraIndigenaModel? existente}) async {
    final formKey = GlobalKey<FormState>();
    final nomeCtrl = TextEditingController(text: existente?.nome ?? '');
    final funaiCtrl = TextEditingController(text: existente?.codigoFunai ?? '');
    final ibgeCtrl = TextEditingController(text: existente?.codigoIbge ?? '');
    final situacaoCtrl = TextEditingController(text: existente?.situacaoFundiaria ?? '');
    final modalidadeCtrl = TextEditingController(text: existente?.modalidade ?? '');
    final areaCtrl = TextEditingController(
      text: existente?.areaHa != null ? existente!.areaHa.toString() : '',
    );
    final crFunaiCtrl = TextEditingController(text: existente?.crFunai ?? '');
    final obsCtrl = TextEditingController(text: existente?.observacoes ?? '');

    String? paisId = existente?.paisId ?? (_paises.isNotEmpty ? _paises.first.id : null);
    final estadoIds = <String>{...?existente?.estados.map((e) => e.id)};
    final municipioIds = <String>{...?existente?.municipios.map((m) => m.id)};

    final salvou = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setDialogState) => AlertDialog(
          title: Text(existente == null ? 'Nova Terra Indígena' : 'Editar Terra Indígena'),
          content: SizedBox(
            width: 560,
            child: Form(
              key: formKey,
              child: SingleChildScrollView(
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    TextFormField(
                      controller: nomeCtrl,
                      decoration: const InputDecoration(labelText: 'Nome da Terra Indígena *'),
                      validator: (v) =>
                          (v == null || v.trim().length < 2) ? 'Informe o nome' : null,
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
                      ],
                    ),
                    const SizedBox(height: 10),
                    DropdownButtonFormField<String>(
                      initialValue: paisId,
                      decoration: const InputDecoration(labelText: 'País'),
                      items: _paises
                          .map((p) => DropdownMenuItem(value: p.id, child: Text(p.nome)))
                          .toList(),
                      onChanged: (v) => setDialogState(() => paisId = v),
                    ),
                    const SizedBox(height: 10),
                    Text('Estados abrangidos (múltipla escolha):',
                        style: Theme.of(ctx).textTheme.labelLarge),
                    Wrap(
                      spacing: 6,
                      children: _estados.map((uf) {
                        final selected = estadoIds.contains(uf.id);
                        return FilterChip(
                          label: Text(uf.nome),
                          selected: selected,
                          onSelected: (v) => setDialogState(() {
                            if (v) {
                              estadoIds.add(uf.id);
                            } else {
                              estadoIds.remove(uf.id);
                            }
                          }),
                        );
                      }).toList(),
                    ),
                    if (_municipios.isNotEmpty) ...[
                      const SizedBox(height: 10),
                      Text('Municípios abrangidos (múltipla escolha):',
                          style: Theme.of(ctx).textTheme.labelLarge),
                      Wrap(
                        spacing: 6,
                        children: _municipios.take(30).map((m) {
                          final selected = municipioIds.contains(m.id);
                          return FilterChip(
                            label: Text(m.nome),
                            selected: selected,
                            onSelected: (v) => setDialogState(() {
                              if (v) {
                                municipioIds.add(m.id);
                              } else {
                                municipioIds.remove(m.id);
                              }
                            }),
                          );
                        }).toList(),
                      ),
                    ],
                    const SizedBox(height: 10),
                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: situacaoCtrl,
                            decoration: const InputDecoration(
                              labelText: 'Situação fundiária',
                              hintText: 'Ex.: Regularizada, Homologada',
                            ),
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: TextFormField(
                            controller: areaCtrl,
                            decoration: const InputDecoration(labelText: 'Área (ha)'),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),
                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: modalidadeCtrl,
                            decoration: const InputDecoration(labelText: 'Modalidade'),
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: TextFormField(
                            controller: crFunaiCtrl,
                            decoration: const InputDecoration(labelText: 'CR FUNAI'),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),
                    TextFormField(
                      controller: obsCtrl,
                      maxLines: 3,
                      decoration: const InputDecoration(
                        labelText: 'Observações (abrangência intermunicipal, histórico, etc.)',
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
          actions: [
            TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Cancelar')),
            FilledButton(
              onPressed: () async {
                if (!formKey.currentState!.validate()) return;
                final repo = ref.read(cadastroRepositoryProvider);
                final payload = <String, dynamic>{
                  'nome': nomeCtrl.text.trim(),
                  'codigo_funai': funaiCtrl.text.trim().isEmpty ? null : funaiCtrl.text.trim(),
                  'codigo_ibge': ibgeCtrl.text.trim().isEmpty ? null : ibgeCtrl.text.trim(),
                  'pais_id': paisId,
                  'estado_ids': estadoIds.toList(),
                  'municipio_ids': municipioIds.toList(),
                  'situacao_fundiaria':
                      situacaoCtrl.text.trim().isEmpty ? null : situacaoCtrl.text.trim(),
                  'modalidade':
                      modalidadeCtrl.text.trim().isEmpty ? null : modalidadeCtrl.text.trim(),
                  'area_ha': double.tryParse(areaCtrl.text.trim().replaceAll(',', '.')),
                  'cr_funai': crFunaiCtrl.text.trim().isEmpty ? null : crFunaiCtrl.text.trim(),
                  'observacoes': obsCtrl.text.trim().isEmpty ? null : obsCtrl.text.trim(),
                };
                if (existente == null) {
                  await repo.criarTerraIndigena(payload);
                } else {
                  await repo.atualizarTerraIndigena(existente.id, payload);
                }
                if (ctx.mounted) Navigator.pop(ctx, true);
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

  Future<void> _excluir(TerraIndigenaModel item) async {
    final confirmar = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Excluir Terra Indígena'),
        content: Text('Deseja excluir logicamente "${item.nome}"?'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Cancelar')),
          FilledButton(onPressed: () => Navigator.pop(ctx, true), child: const Text('Excluir')),
        ],
      ),
    );
    if (confirmar == true) {
      await ref.read(cadastroRepositoryProvider).excluirTerraIndigena(item.id);
      await _carregarTudo();
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Terras Indígenas')),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: () => _abrirFormulario(),
        icon: const Icon(Icons.add),
        label: const Text('Nova TI'),
      ),
      body: Column(
        children: [
          Padding(
            padding: const EdgeInsets.all(16),
            child: TextField(
              decoration: const InputDecoration(
                labelText: 'Buscar Terra Indígena (tolerante a acentos)',
                prefixIcon: Icon(Icons.search),
              ),
              onSubmitted: (v) {
                _busca = v;
                _carregarTudo();
              },
            ),
          ),
          Expanded(
            child: _carregando
                ? const Center(child: CircularProgressIndicator())
                : _erro != null
                    ? Center(child: Text('Erro: $_erro'))
                    : _itens.isEmpty
                        ? const Center(child: Text('Nenhuma Terra Indígena cadastrada.'))
                        : ListView.separated(
                            itemCount: _itens.length,
                            separatorBuilder: (_, _) => const Divider(height: 1),
                            itemBuilder: (ctx, i) {
                              final ti = _itens[i];
                              final ufs = ti.estados.map((e) => e.nome).join(', ');
                              final muns = ti.municipios.map((m) => m.nome).join(', ');
                              return ListTile(
                                title: Text(ti.nome),
                                subtitle: Text(
                                  [
                                    if (ti.codigoFunai != null) 'FUNAI: ${ti.codigoFunai}',
                                    if (ti.codigoIbge != null) 'IBGE: ${ti.codigoIbge}',
                                    if (ufs.isNotEmpty) 'UF(s): $ufs',
                                    if (muns.isNotEmpty) 'Município(s): $muns',
                                  ].join(' • '),
                                ),
                                trailing: Row(
                                  mainAxisSize: MainAxisSize.min,
                                  children: [
                                    IconButton(
                                      icon: const Icon(Icons.edit_outlined),
                                      onPressed: () => _abrirFormulario(existente: ti),
                                    ),
                                    IconButton(
                                      icon: const Icon(Icons.delete_outline),
                                      onPressed: () => _excluir(ti),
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
