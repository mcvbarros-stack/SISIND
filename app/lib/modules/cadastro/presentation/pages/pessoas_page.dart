// ignore: deprecated_member_use
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/auth/auth_provider.dart';
import '../../../../core/utils/date_br.dart';
import '../../data/models/aldeia_model.dart';
import '../../data/models/pais_model.dart';
import '../../data/models/pessoa_model.dart';
import '../../data/models/terra_indigena_model.dart';
import '../../data/repositories/cadastro_repository.dart';
import '../../domain/entities/etnia.dart';

class PessoasPage extends ConsumerStatefulWidget {
  const PessoasPage({super.key});

  @override
  ConsumerState<PessoasPage> createState() => _PessoasPageState();
}

class _PessoasPageState extends ConsumerState<PessoasPage> {
  String _busca = '';
  String? _racaFiltro;
  bool _carregando = true;
  String? _erro;
  List<PessoaModel> _itens = const [];
  List<Etnia> _etnias = const [];
  List<TerraIndigenaModel> _terrasIndigenas = const [];
  List<AldeiaModel> _aldeias = const [];
  List<PaisModel> _paises = const [];
  List<RefResumoModel> _estados = const [];

  static const _racas = <MapEntry<String, String>>[
    MapEntry('INDIGENA', 'Indígena'),
    MapEntry('BRANCA', 'Branca'),
    MapEntry('PRETA', 'Preta'),
    MapEntry('PARDA', 'Parda'),
    MapEntry('AMARELA', 'Amarela'),
    MapEntry('NAO_DECLARADA', 'Não declarada'),
  ];

  static const _modeloCsv =
      'nome_civil;nome_indigena;data_nascimento;nome_mae;raca_cor;etnia_nome;aldeia_nome;consentimento_registrado\n'
      'Maria Tikúna;Wera;15/03/1995;Ana Tikúna;Indígena;Tikúna;Aldeia Umariaçu;sim\n';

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
        repo.listarPessoasCompletas(busca: _busca, racaCor: _racaFiltro),
        repo.listarEtnias(),
        repo.listarTerrasIndigenas(),
        repo.listarAldeias(),
        repo.listarPaises(),
        repo.listarEstados(),
      ]);
      if (!mounted) return;
      setState(() {
        _itens = results[0] as List<PessoaModel>;
        _etnias = results[1] as List<Etnia>;
        _terrasIndigenas = results[2] as List<TerraIndigenaModel>;
        _aldeias = results[3] as List<AldeiaModel>;
        _paises = results[4] as List<PaisModel>;
        _estados = results[5] as List<RefResumoModel>;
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

  Future<void> _selecionarDataBr(
    BuildContext ctx,
    TextEditingController ctrl,
  ) async {
    final inicial = DateBr.parse(ctrl.text) ?? DateTime.now();
    final escolhida = await showDatePicker(
      context: ctx,
      initialDate: inicial,
      firstDate: DateTime(1900),
      lastDate: DateTime(2100),
    );
    if (escolhida != null) {
      ctrl.text = DateBr.formatar(escolhida);
    }
  }

  Future<void> _abrirEdicao(PessoaModel pessoa) async {
    final repo = ref.read(cadastroRepositoryProvider);
    final formKey = GlobalKey<FormState>();
    final nomeCivilCtrl = TextEditingController(text: pessoa.nomeCivil);
    final nomeIndCtrl = TextEditingController(text: pessoa.nomeIndigena ?? '');
    final nomeMaeCtrl = TextEditingController(text: pessoa.nomeMae ?? '');
    final nascCtrl = TextEditingController(text: DateBr.isoParaBr(pessoa.dataNascimento));

    String? raca = pessoa.racaCor;
    String? etniaId = pessoa.dadosIndigenas?.etniaId;
    String? tiId = pessoa.dadosIndigenas?.terraIndigenaId;
    String? aldeiaId = pessoa.dadosIndigenas?.aldeiaId;
    String? indPaisId = pessoa.dadosIndigenas?.paisId;
    String? indEstadoId = pessoa.dadosIndigenas?.estadoId;
    String? indMunicipioId = pessoa.dadosIndigenas?.municipioId;
    List<RefResumoModel> indMunicipios = indEstadoId != null
        ? await repo.listarMunicipios(estadoId: indEstadoId)
        : const [];

    if (!mounted) return;

    final salvou = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setDialogState) => AlertDialog(
          title: const Text('Editar Pessoa'),
          content: SizedBox(
            width: 560,
            child: Form(
              key: formKey,
              child: SingleChildScrollView(
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    TextFormField(
                      controller: nomeCivilCtrl,
                      decoration: const InputDecoration(labelText: 'Nome civil *'),
                      validator: (v) =>
                          (v == null || v.trim().length < 2) ? 'Informe o nome civil' : null,
                    ),
                    const SizedBox(height: 10),
                    TextFormField(
                      controller: nomeIndCtrl,
                      decoration: const InputDecoration(labelText: 'Nome indígena'),
                    ),
                    const SizedBox(height: 10),
                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: nascCtrl,
                            decoration: InputDecoration(
                              labelText: 'Nascimento (DD/MM/AAAA)',
                              hintText: 'Ex.: 15/03/1995',
                              suffixIcon: IconButton(
                                icon: const Icon(Icons.calendar_today_outlined),
                                onPressed: () => _selecionarDataBr(ctx, nascCtrl),
                              ),
                            ),
                            validator: (v) => DateBr.validar(v),
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: DropdownButtonFormField<String?>(
                            initialValue: raca,
                            decoration: const InputDecoration(labelText: 'Raça / Cor'),
                            items: [
                              const DropdownMenuItem<String?>(
                                value: null,
                                child: Text('Não informada'),
                              ),
                              ..._racas.map(
                                (e) => DropdownMenuItem<String?>(
                                  value: e.key,
                                  child: Text(e.value),
                                ),
                              ),
                            ],
                            onChanged: (v) => setDialogState(() => raca = v),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),
                    TextFormField(
                      controller: nomeMaeCtrl,
                      decoration: const InputDecoration(labelText: 'Nome da mãe'),
                    ),
                    if (raca == 'INDIGENA') ...[
                      const SizedBox(height: 14),
                      const Divider(),
                      Text(
                        'Dados Indígenas (obrigatório para raça Indígena)',
                        style: Theme.of(ctx).textTheme.labelLarge,
                      ),
                      const SizedBox(height: 8),
                      DropdownButtonFormField<String?>(
                        initialValue: _etnias.any((e) => e.id == etniaId) ? etniaId : null,
                        isExpanded: true,
                        decoration: const InputDecoration(labelText: 'Nome da Etnia *'),
                        items: _etnias
                            .map(
                              (e) => DropdownMenuItem<String?>(
                                value: e.id,
                                child: Text(e.nome, overflow: TextOverflow.ellipsis),
                              ),
                            )
                            .toList(),
                        validator: (v) =>
                            raca == 'INDIGENA' && v == null ? 'Selecione a etnia' : null,
                        onChanged: (v) => setDialogState(() => etniaId = v),
                      ),
                      const SizedBox(height: 10),
                      DropdownButtonFormField<String?>(
                        initialValue:
                            _terrasIndigenas.any((t) => t.id == tiId) ? tiId : null,
                        isExpanded: true,
                        decoration: const InputDecoration(labelText: 'Terra Indígena'),
                        items: [
                          const DropdownMenuItem<String?>(
                            value: null,
                            child: Text('Não vinculada / Fora de TI'),
                          ),
                          ..._terrasIndigenas.map(
                            (t) => DropdownMenuItem<String?>(
                              value: t.id,
                              child: Text(t.nome, overflow: TextOverflow.ellipsis),
                            ),
                          ),
                        ],
                        onChanged: (v) => setDialogState(() => tiId = v),
                      ),
                      const SizedBox(height: 10),
                      DropdownButtonFormField<String?>(
                        initialValue:
                            _aldeias.any((a) => a.id == aldeiaId) ? aldeiaId : null,
                        isExpanded: true,
                        decoration: const InputDecoration(labelText: 'Aldeia'),
                        items: [
                          const DropdownMenuItem<String?>(
                            value: null,
                            child: Text('Não vinculada'),
                          ),
                          ..._aldeias.map(
                            (a) => DropdownMenuItem<String?>(
                              value: a.id,
                              child: Text(a.nome, overflow: TextOverflow.ellipsis),
                            ),
                          ),
                        ],
                        onChanged: (v) => setDialogState(() => aldeiaId = v),
                      ),
                      const SizedBox(height: 10),
                      DropdownButtonFormField<String?>(
                        initialValue:
                            _paises.any((p) => p.id == indPaisId) ? indPaisId : null,
                        isExpanded: true,
                        decoration: const InputDecoration(labelText: 'País'),
                        items: [
                          const DropdownMenuItem<String?>(
                            value: null,
                            child: Text('Não informado'),
                          ),
                          ..._paises.map(
                            (p) => DropdownMenuItem<String?>(
                              value: p.id,
                              child: Text(p.nome, overflow: TextOverflow.ellipsis),
                            ),
                          ),
                        ],
                        onChanged: (v) => setDialogState(() => indPaisId = v),
                      ),
                      const SizedBox(height: 10),
                      DropdownButtonFormField<String?>(
                        initialValue:
                            _estados.any((e) => e.id == indEstadoId) ? indEstadoId : null,
                        isExpanded: true,
                        decoration: const InputDecoration(labelText: 'Estado (UF)'),
                        items: [
                          const DropdownMenuItem<String?>(
                            value: null,
                            child: Text('Não informado'),
                          ),
                          ..._estados.map(
                            (e) => DropdownMenuItem<String?>(
                              value: e.id,
                              child: Text(e.nome, overflow: TextOverflow.ellipsis),
                            ),
                          ),
                        ],
                        onChanged: (v) async {
                          setDialogState(() {
                            indEstadoId = v;
                            indMunicipioId = null;
                            indMunicipios = const [];
                          });
                          if (v != null) {
                            final muns = await repo.listarMunicipios(estadoId: v);
                            setDialogState(() => indMunicipios = muns);
                          }
                        },
                      ),
                      const SizedBox(height: 10),
                      DropdownButtonFormField<String?>(
                        key: ValueKey('edit_ind_mun_${indEstadoId}_${indMunicipios.length}'),
                        initialValue: indMunicipios.any((m) => m.id == indMunicipioId)
                            ? indMunicipioId
                            : null,
                        isExpanded: true,
                        decoration: const InputDecoration(labelText: 'Município'),
                        items: [
                          const DropdownMenuItem<String?>(
                            value: null,
                            child: Text('Selecione o município'),
                          ),
                          ...indMunicipios.map(
                            (m) => DropdownMenuItem<String?>(
                              value: m.id,
                              child: Text(m.nome, overflow: TextOverflow.ellipsis),
                            ),
                          ),
                        ],
                        onChanged: (v) => setDialogState(() => indMunicipioId = v),
                      ),
                    ],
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
                String? etniaNome;
                for (final e in _etnias) {
                  if (e.id == etniaId) etniaNome = e.nome;
                }
                String? tiNome;
                for (final t in _terrasIndigenas) {
                  if (t.id == tiId) tiNome = t.nome;
                }
                String? aldeiaNome;
                for (final a in _aldeias) {
                  if (a.id == aldeiaId) aldeiaNome = a.nome;
                }

                final payload = <String, dynamic>{
                  'nome_civil': nomeCivilCtrl.text.trim(),
                  'nome_indigena':
                      nomeIndCtrl.text.trim().isEmpty ? null : nomeIndCtrl.text.trim(),
                  'data_nascimento': DateBr.brParaIso(nascCtrl.text),
                  'nome_mae': nomeMaeCtrl.text.trim().isEmpty ? null : nomeMaeCtrl.text.trim(),
                  'raca_cor': raca,
                  if (raca == 'INDIGENA')
                    'dados_indigenas': {
                      'etnia_id': etniaId,
                      'etnia_nome_informado': etniaNome,
                      'terra_indigena_id': tiId,
                      'terra_indigena_nome_informado': tiNome,
                      'aldeia_id': aldeiaId,
                      'aldeia_nome_informado': aldeiaNome,
                      'pais_id': indPaisId,
                      'estado_id': indEstadoId,
                      'municipio_id': indMunicipioId,
                      'coordenada_restrita': true,
                    },
                };
                try {
                  await repo.atualizarPessoa(pessoa.id, payload);
                  if (ctx.mounted) Navigator.of(ctx).pop(true);
                } catch (e) {
                  if (!ctx.mounted) return;
                  ScaffoldMessenger.of(ctx).showSnackBar(
                    SnackBar(content: Text('Erro ao atualizar pessoa: $e')),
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

  Future<void> _excluir(PessoaModel pessoa) async {
    final confirmar = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Excluir Pessoa'),
        content: Text('Deseja excluir "${pessoa.nomeCivil}" (exclusão lógica)?'),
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
      await ref.read(cadastroRepositoryProvider).excluirPessoa(pessoa.id);
      await _carregarTudo();
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Erro ao excluir pessoa: $e')),
      );
    }
  }

  Future<void> _abrirHistoricoResidencia(PessoaModel pessoa) async {
    final repo = ref.read(cadastroRepositoryProvider);
    final podeEscrever = ref.read(authProvider).hasPermission('cadastro:write');
    List<ResidenciaHistoricoModel> registros = const [];
    bool carregando = true;
    String? erro;

    await showDialog<void>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setDialogState) {
          Future<void> recarregar() async {
            setDialogState(() {
              carregando = true;
              erro = null;
            });
            try {
              final lista = await repo.listarHistoricoResidencia(pessoa.id);
              setDialogState(() {
                registros = lista;
                carregando = false;
              });
            } catch (e) {
              setDialogState(() {
                erro = e.toString();
                carregando = false;
              });
            }
          }

          if (carregando && erro == null && registros.isEmpty) {
            Future.microtask(recarregar);
          }

          return AlertDialog(
            title: Text('Histórico de Residência — ${pessoa.nomeCivil}'),
            content: SizedBox(
              width: 580,
              height: 360,
              child: carregando
                  ? const Center(child: CircularProgressIndicator())
                  : erro != null
                      ? Center(child: Text('Erro: $erro'))
                      : registros.isEmpty
                          ? const Center(
                              child: Text('Nenhum histórico de residência registrado.'),
                            )
                          : ListView.separated(
                              itemCount: registros.length,
                              separatorBuilder: (_, _) => const Divider(height: 1),
                              itemBuilder: (context, idx) {
                                final h = registros[idx];
                                final local = [
                                  if (h.aldeia != null) 'Aldeia: ${h.aldeia!.nome}',
                                  if (h.municipio != null) 'Município: ${h.municipio!.nome}',
                                ].join(' • ');
                                final inicioBr = DateBr.isoParaBr(h.dataInicio);
                                final periodo = h.dataFim != null
                                    ? '$inicioBr até ${DateBr.isoParaBr(h.dataFim)}'
                                    : '$inicioBr — Atual';
                                return ListTile(
                                  title: Text(local.isNotEmpty ? local : 'Local vinculado'),
                                  subtitle: Text(
                                    h.observacoes != null
                                        ? '$periodo • ${h.observacoes}'
                                        : periodo,
                                  ),
                                  trailing: podeEscrever
                                      ? IconButton(
                                          tooltip: 'Remover',
                                          icon: const Icon(Icons.delete_outline),
                                          onPressed: () async {
                                            await repo.excluirHistoricoResidencia(
                                              pessoa.id,
                                              h.id,
                                            );
                                            await recarregar();
                                          },
                                        )
                                      : null,
                                );
                              },
                            ),
            ),
            actions: [
              if (podeEscrever)
                FilledButton.tonalIcon(
                  onPressed: () async {
                    final criou = await _abrirNovoHistorico(pessoa);
                    if (criou) await recarregar();
                  },
                  icon: const Icon(Icons.add),
                  label: const Text('Nova Residência'),
                ),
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

  Future<bool> _abrirNovoHistorico(PessoaModel pessoa) async {
    final repo = ref.read(cadastroRepositoryProvider);
    final formKey = GlobalKey<FormState>();
    String? aldeiaId;
    String? estadoId;
    String? municipioId;
    List<RefResumoModel> municipiosEstado = const [];
    bool encerrarAnterior = true;
    final inicioCtrl = TextEditingController(text: DateBr.formatar(DateTime.now()));
    final fimCtrl = TextEditingController();
    final obsCtrl = TextEditingController();

    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setDialogState) => AlertDialog(
          title: const Text('Adicionar Residência ao Histórico'),
          content: SizedBox(
            width: 500,
            child: Form(
              key: formKey,
              child: SingleChildScrollView(
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    DropdownButtonFormField<String?>(
                      initialValue: aldeiaId,
                      isExpanded: true,
                      decoration: const InputDecoration(labelText: 'Aldeia / Comunidade'),
                      items: [
                        const DropdownMenuItem<String?>(
                          value: null,
                          child: Text('Não informada'),
                        ),
                        ..._aldeias.map(
                          (a) => DropdownMenuItem<String?>(value: a.id, child: Text(a.nome)),
                        ),
                      ],
                      onChanged: (v) => setDialogState(() => aldeiaId = v),
                    ),
                    const SizedBox(height: 10),
                    DropdownButtonFormField<String?>(
                      initialValue: estadoId,
                      isExpanded: true,
                      decoration: const InputDecoration(labelText: 'Estado (UF)'),
                      items: [
                        const DropdownMenuItem<String?>(
                          value: null,
                          child: Text('Selecione o estado'),
                        ),
                        ..._estados.map(
                          (e) => DropdownMenuItem<String?>(value: e.id, child: Text(e.nome)),
                        ),
                      ],
                      onChanged: (v) async {
                        setDialogState(() {
                          estadoId = v;
                          municipioId = null;
                          municipiosEstado = const [];
                        });
                        if (v != null) {
                          final muns = await repo.listarMunicipios(estadoId: v);
                          setDialogState(() => municipiosEstado = muns);
                        }
                      },
                    ),
                    const SizedBox(height: 10),
                    DropdownButtonFormField<String?>(
                      key: ValueKey('hist_mun_${estadoId}_${municipiosEstado.length}'),
                      initialValue: municipiosEstado.any((m) => m.id == municipioId)
                          ? municipioId
                          : null,
                      isExpanded: true,
                      decoration: const InputDecoration(labelText: 'Município'),
                      items: [
                        const DropdownMenuItem<String?>(
                          value: null,
                          child: Text('Não informado'),
                        ),
                        ...municipiosEstado.map(
                          (m) => DropdownMenuItem<String?>(value: m.id, child: Text(m.nome)),
                        ),
                      ],
                      onChanged: (v) => setDialogState(() => municipioId = v),
                    ),
                    const SizedBox(height: 10),
                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: inicioCtrl,
                            decoration: InputDecoration(
                              labelText: 'Data início * (DD/MM/AAAA)',
                              suffixIcon: IconButton(
                                icon: const Icon(Icons.calendar_today_outlined),
                                onPressed: () => _selecionarDataBr(ctx, inicioCtrl),
                              ),
                            ),
                            validator: (v) => DateBr.validar(v, obrigatoria: true),
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: TextFormField(
                            controller: fimCtrl,
                            decoration: InputDecoration(
                              labelText: 'Data fim (DD/MM/AAAA)',
                              suffixIcon: IconButton(
                                icon: const Icon(Icons.calendar_today_outlined),
                                onPressed: () => _selecionarDataBr(ctx, fimCtrl),
                              ),
                            ),
                            validator: (v) => DateBr.validar(v),
                          ),
                        ),
                      ],
                    ),
                    SwitchListTile(
                      contentPadding: EdgeInsets.zero,
                      title: const Text('Encerrar residência anterior em aberto'),
                      value: encerrarAnterior,
                      onChanged: (v) => setDialogState(() => encerrarAnterior = v),
                    ),
                    TextFormField(
                      controller: obsCtrl,
                      maxLines: 2,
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
                if (aldeiaId == null && municipioId == null) {
                  ScaffoldMessenger.of(ctx).showSnackBar(
                    const SnackBar(content: Text('Selecione ao menos uma aldeia ou município.')),
                  );
                  return;
                }
                try {
                  await repo.criarHistoricoResidencia(
                    pessoa.id,
                    {
                      'aldeia_id': aldeiaId,
                      'municipio_id': municipioId,
                      'data_inicio': DateBr.brParaIso(inicioCtrl.text),
                      'data_fim': DateBr.brParaIso(fimCtrl.text),
                      'encerrar_anterior': encerrarAnterior,
                      'observacoes': obsCtrl.text.trim().isEmpty ? null : obsCtrl.text.trim(),
                    },
                  );
                  if (ctx.mounted) Navigator.of(ctx).pop(true);
                } catch (e) {
                  if (!ctx.mounted) return;
                  ScaffoldMessenger.of(ctx).showSnackBar(
                    SnackBar(content: Text('Erro ao salvar histórico: $e')),
                  );
                }
              },
              child: const Text('Salvar'),
            ),
          ],
        ),
      ),
    );
    return ok == true;
  }

  Future<void> _abrirImportacaoCsv() async {
    final csvCtrl = TextEditingController(text: _modeloCsv);
    bool simular = true;
    bool ignorarDuplicados = true;
    bool enviando = false;
    CsvImportResumoModel? resumo;

    await showDialog<void>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setDialogState) => AlertDialog(
          title: const Text('Importação em Lote (CSV)'),
          content: SizedBox(
            width: 620,
            child: SingleChildScrollView(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  const Text(
                    'Cole o conteúdo CSV (separado por ";" ou ",") com cabeçalho. '
                    'Recomendado executar primeiro em modo "Simular" para validar sem gravar.',
                  ),
                  const SizedBox(height: 10),
                  TextField(
                    controller: csvCtrl,
                    maxLines: 8,
                    decoration: const InputDecoration(
                      labelText: 'Conteúdo CSV',
                      alignLabelWithHint: true,
                    ),
                  ),
                  SwitchListTile(
                    contentPadding: EdgeInsets.zero,
                    title: const Text('Simular importação (dry-run, sem gravar no banco)'),
                    value: simular,
                    onChanged: (v) => setDialogState(() => simular = v),
                  ),
                  SwitchListTile(
                    contentPadding: EdgeInsets.zero,
                    title: const Text('Ignorar duplicados automaticamente'),
                    value: ignorarDuplicados,
                    onChanged: (v) => setDialogState(() => ignorarDuplicados = v),
                  ),
                  if (resumo != null) ...[
                    const Divider(),
                    Text(
                      resumo!.simulado ? 'Resultado da Simulação:' : 'Resultado da Importação:',
                      style: Theme.of(ctx).textTheme.titleSmall,
                    ),
                    const SizedBox(height: 6),
                    Text(
                      'Linhas: ${resumo!.totalLinhas} • '
                      'Importados: ${resumo!.importados} • '
                      'Duplicados ignorados: ${resumo!.duplicadosIgnorados} • '
                      'Erros: ${resumo!.erros}',
                    ),
                    if (resumo!.detalhesErros.isNotEmpty) ...[
                      const SizedBox(height: 6),
                      ...resumo!.detalhesErros.take(5).map(
                            (e) => Text(
                              'Linha ${e.linha} (${e.nomeCivil ?? "-"}): ${e.erro}',
                              style: TextStyle(color: Theme.of(ctx).colorScheme.error),
                            ),
                          ),
                    ],
                  ],
                ],
              ),
            ),
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.of(ctx).pop(),
              child: const Text('Fechar'),
            ),
            FilledButton.icon(
              onPressed: enviando
                  ? null
                  : () async {
                      setDialogState(() => enviando = true);
                      try {
                        final res = await ref.read(cadastroRepositoryProvider).importarPessoasCsv(
                              conteudoCsv: csvCtrl.text,
                              simular: simular,
                              ignorarDuplicados: ignorarDuplicados,
                            );
                        setDialogState(() {
                          resumo = res;
                          enviando = false;
                        });
                        if (!simular && res.importados > 0) {
                          await _carregarTudo();
                        }
                      } catch (e) {
                        setDialogState(() => enviando = false);
                        if (!ctx.mounted) return;
                        ScaffoldMessenger.of(ctx).showSnackBar(
                          SnackBar(content: Text('Erro na importação CSV: $e')),
                        );
                      }
                    },
              icon: const Icon(Icons.upload_file_outlined),
              label: Text(simular ? 'Validar CSV' : 'Importar CSV'),
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final podeEscrever = ref.watch(authProvider).hasPermission('cadastro:write');

    return Scaffold(
      appBar: AppBar(
        title: const Text('Pessoas Cadastradas'),
        actions: [
          if (podeEscrever)
            TextButton.icon(
              onPressed: _abrirImportacaoCsv,
              icon: const Icon(Icons.upload_file_outlined),
              label: const Text('Importar CSV'),
            ),
          IconButton(
            tooltip: 'Atualizar',
            icon: const Icon(Icons.refresh),
            onPressed: _carregarTudo,
          ),
        ],
      ),
      floatingActionButton: podeEscrever
          ? FloatingActionButton.extended(
              onPressed: () async {
                await context.push('/cadastro/pessoas/novo');
                await _carregarTudo();
              },
              icon: const Icon(Icons.person_add_outlined),
              label: const Text('Nova Pessoa'),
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
                      labelText: 'Busca tolerante a grafia (nome, mãe ou CPF)',
                      prefixIcon: Icon(Icons.search),
                    ),
                    onChanged: (v) {
                      _busca = v;
                      _carregarTudo();
                    },
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: DropdownButtonFormField<String?>(
                    initialValue: _racaFiltro,
                    decoration: const InputDecoration(labelText: 'Raça / Cor'),
                    items: [
                      const DropdownMenuItem<String?>(
                        value: null,
                        child: Text('Todas'),
                      ),
                      ..._racas.map(
                        (e) => DropdownMenuItem<String?>(
                          value: e.key,
                          child: Text(e.value),
                        ),
                      ),
                    ],
                    onChanged: (v) {
                      _racaFiltro = v;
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
                          child: Text('Erro ao carregar pessoas: $_erro'),
                        ),
                      )
                    : _itens.isEmpty
                        ? const Center(child: Text('Nenhuma pessoa encontrada.'))
                        : ListView.separated(
                            itemCount: _itens.length,
                            separatorBuilder: (_, _) => const Divider(height: 1),
                            itemBuilder: (context, index) {
                              final p = _itens[index];
                              final titulo = (p.nomeIndigena != null && p.nomeIndigena!.isNotEmpty)
                                  ? '${p.nomeCivil} (${p.nomeIndigena})'
                                  : p.nomeCivil;
                              final detalhes = [
                                if (p.racaCor != null) p.racaCor!,
                                if (p.dadosIndigenas?.etniaNomeInformado != null)
                                  'Etnia: ${p.dadosIndigenas!.etniaNomeInformado}',
                                if (p.dataNascimento != null)
                                  'Nasc.: ${DateBr.isoParaBr(p.dataNascimento)}',
                                if (p.nomeMae != null) 'Mãe: ${p.nomeMae}',
                              ].join(' • ');
                              return ListTile(
                                leading: const Icon(Icons.person_outline),
                                title: Text(titulo),
                                subtitle: detalhes.isNotEmpty ? Text(detalhes) : null,
                                trailing: Row(
                                  mainAxisSize: MainAxisSize.min,
                                  children: [
                                    IconButton(
                                      tooltip: 'Histórico de residência',
                                      icon: const Icon(Icons.history),
                                      onPressed: () => _abrirHistoricoResidencia(p),
                                    ),
                                    if (podeEscrever) ...[
                                      IconButton(
                                        tooltip: 'Editar',
                                        icon: const Icon(Icons.edit_outlined),
                                        onPressed: () => _abrirEdicao(p),
                                      ),
                                      IconButton(
                                        tooltip: 'Excluir',
                                        icon: const Icon(Icons.delete_outline),
                                        onPressed: () => _excluir(p),
                                      ),
                                    ],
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
