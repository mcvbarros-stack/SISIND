// ignore: deprecated_member_use
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/auth/auth_provider.dart';
import '../../data/models/aldeia_model.dart';
import '../../data/models/instituicao_model.dart';
import '../../data/models/pais_model.dart';
import '../../data/models/terra_indigena_model.dart';
import '../../data/repositories/cadastro_repository.dart';

class InstituicoesPage extends ConsumerStatefulWidget {
  const InstituicoesPage({super.key});

  @override
  ConsumerState<InstituicoesPage> createState() => _InstituicoesPageState();
}

class _InstituicoesPageState extends ConsumerState<InstituicoesPage> {
  String _busca = '';
  String? _tipoFiltro;
  bool _carregando = true;
  String? _erro;
  List<InstituicaoModel> _itens = const [];
  List<PaisModel> _paises = const [];
  List<RefResumoModel> _estados = const [];
  List<TerraIndigenaModel> _tis = const [];
  List<AldeiaModel> _aldeias = const [];

  static const _tipos = <MapEntry<String, String>>[
    MapEntry('ESCOLA', 'Escola Indígena / Regular'),
    MapEntry('UBS', 'UBS / Unidade Básica de Saúde'),
    MapEntry('DSEI', 'DSEI (Distrito Sanitário Especial Indígena)'),
    MapEntry('POLO_BASE', 'Polo Base de Saúde'),
    MapEntry('ONG', 'ONG / Associação Indígena'),
    MapEntry('ABRIGO', 'Abrigo / Casa de Acolhimento'),
    MapEntry('ORGAO_PUBLICO', 'Órgão Público (FUNAI, CRAS, etc.)'),
    MapEntry('OUTRO', 'Outro'),
  ];

  String _labelTipo(String tipo) {
    return _tipos.firstWhere(
      (e) => e.key == tipo,
      orElse: () => MapEntry(tipo, tipo),
    ).value;
  }

  String? _idBrasil(List<PaisModel> paises) {
    for (final p in paises) {
      if (p.codigoIso.toUpperCase() == 'BRA' || p.nome.toLowerCase() == 'brasil') {
        return p.id;
      }
    }
    return paises.isNotEmpty ? paises.first.id : null;
  }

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
        repo.listarInstituicoes(busca: _busca, tipo: _tipoFiltro),
        repo.listarPaises(),
        repo.listarEstados(),
        repo.listarTerrasIndigenas(),
        repo.listarAldeias(),
      ]);
      if (!mounted) return;
      setState(() {
        _itens = results[0] as List<InstituicaoModel>;
        _paises = results[1] as List<PaisModel>;
        _estados = results[2] as List<RefResumoModel>;
        _tis = results[3] as List<TerraIndigenaModel>;
        _aldeias = results[4] as List<AldeiaModel>;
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

  Future<void> _abrirFormulario({InstituicaoModel? existente}) async {
    final repo = ref.read(cadastroRepositoryProvider);
    // Recarrega TIs e Aldeias para garantir menus suspensos atualizados
    try {
      final refResults = await Future.wait([
        repo.listarTerrasIndigenas(),
        repo.listarAldeias(),
      ]);
      if (mounted) {
        setState(() {
          _tis = refResults[0] as List<TerraIndigenaModel>;
          _aldeias = refResults[1] as List<AldeiaModel>;
        });
      }
    } catch (_) {}

    final formKey = GlobalKey<FormState>();
    String tipo = existente?.tipo ?? 'ESCOLA';
    final nomeCtrl = TextEditingController(text: existente?.nome ?? '');
    final cnpjCtrl = TextEditingController(text: existente?.cnpj ?? '');
    final inepCtrl = TextEditingController(text: existente?.codigoInep ?? '');
    final cnesCtrl = TextEditingController(text: existente?.codigoCnes ?? '');
    final enderecoCtrl = TextEditingController(text: existente?.endereco ?? '');
    final telefoneCtrl = TextEditingController(text: existente?.telefone ?? '');
    final emailCtrl = TextEditingController(text: existente?.email ?? '');
    final respCtrl = TextEditingController(text: existente?.responsavel ?? '');
    final latCtrl = TextEditingController(
      text: existente?.latitude != null ? existente!.latitude.toString() : '',
    );
    final lngCtrl = TextEditingController(
      text: existente?.longitude != null ? existente!.longitude.toString() : '',
    );
    final obsCtrl = TextEditingController(text: existente?.observacoes ?? '');

    String? paisId = existente?.paisId ?? _idBrasil(_paises);
    String? estadoId = existente?.estadoId;
    String? municipioId = existente?.municipioId;
    String? tiId = existente?.terraIndigenaId; // padrão null = "Não vinculada"
    String? aldeiaId = existente?.aldeiaId; // padrão null = "Não vinculada"
    bool coordRestrita = existente?.coordenadaRestrita ?? false;

    List<RefResumoModel> estadosPais = paisId != null
        ? await repo.listarEstados(paisId: paisId)
        : List<RefResumoModel>.from(_estados);
    List<RefResumoModel> municipiosEstado = estadoId != null
        ? await repo.listarMunicipios(estadoId: estadoId)
        : const [];

    if (!mounted) return;

    final salvou = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setDialogState) => AlertDialog(
          title: Text(existente == null ? 'Nova Instituição' : 'Editar Instituição'),
          content: SizedBox(
            width: 580,
            child: Form(
              key: formKey,
              child: SingleChildScrollView(
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    DropdownButtonFormField<String>(
                      initialValue: tipo,
                      isExpanded: true,
                      decoration: const InputDecoration(labelText: 'Tipo de Instituição *'),
                      items: _tipos
                          .map(
                            (e) => DropdownMenuItem<String>(
                              value: e.key,
                              child: Text(e.value),
                            ),
                          )
                          .toList(),
                      onChanged: (v) {
                        if (v != null) setDialogState(() => tipo = v);
                      },
                    ),
                    const SizedBox(height: 10),
                    TextFormField(
                      controller: nomeCtrl,
                      decoration: const InputDecoration(labelText: 'Nome da Instituição *'),
                      validator: (v) =>
                          (v == null || v.trim().length < 2) ? 'Informe o nome' : null,
                    ),
                    const SizedBox(height: 10),
                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: cnpjCtrl,
                            decoration: const InputDecoration(labelText: 'CNPJ'),
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: TextFormField(
                            controller: inepCtrl,
                            decoration: const InputDecoration(labelText: 'Código INEP'),
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: TextFormField(
                            controller: cnesCtrl,
                            decoration: const InputDecoration(labelText: 'Código CNES'),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),
                    TextFormField(
                      controller: enderecoCtrl,
                      decoration: const InputDecoration(labelText: 'Endereço'),
                    ),
                    const SizedBox(height: 10),
                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: telefoneCtrl,
                            decoration: const InputDecoration(labelText: 'Telefone'),
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: TextFormField(
                            controller: emailCtrl,
                            decoration: const InputDecoration(labelText: 'E-mail'),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),
                    TextFormField(
                      controller: respCtrl,
                      decoration: const InputDecoration(labelText: 'Responsável / Coordenação'),
                    ),
                    const SizedBox(height: 10),
                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: latCtrl,
                            keyboardType: const TextInputType.numberWithOptions(
                              signed: true,
                              decimal: true,
                            ),
                            decoration: const InputDecoration(
                              labelText: 'Latitude',
                              hintText: 'Ex.: 2.823500',
                            ),
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: TextFormField(
                            controller: lngCtrl,
                            keyboardType: const TextInputType.numberWithOptions(
                              signed: true,
                              decimal: true,
                            ),
                            decoration: const InputDecoration(
                              labelText: 'Longitude',
                              hintText: 'Ex.: -60.675800',
                            ),
                          ),
                        ),
                      ],
                    ),
                    SwitchListTile(
                      contentPadding: EdgeInsets.zero,
                      title: const Text('Restringir coordenadas exatas (LGPD)'),
                      value: coordRestrita,
                      onChanged: (v) => setDialogState(() => coordRestrita = v),
                    ),
                    const SizedBox(height: 6),
                    DropdownButtonFormField<String?>(
                      key: ValueKey('inst_pais_$paisId'),
                      initialValue: _paises.any((p) => p.id == paisId) ? paisId : null,
                      isExpanded: true,
                      decoration: const InputDecoration(labelText: 'País'),
                      items: [
                        const DropdownMenuItem<String?>(value: null, child: Text('Não informado')),
                        ..._paises.map(
                          (p) => DropdownMenuItem<String?>(
                            value: p.id,
                            child: Text(p.nome, overflow: TextOverflow.ellipsis),
                          ),
                        ),
                      ],
                      onChanged: (v) async {
                        setDialogState(() {
                          paisId = v;
                          estadoId = null;
                          municipioId = null;
                          estadosPais = const [];
                          municipiosEstado = const [];
                        });
                        if (v != null) {
                          final ests = await repo.listarEstados(paisId: v);
                          setDialogState(() => estadosPais = ests);
                        }
                      },
                    ),
                    const SizedBox(height: 10),
                    DropdownButtonFormField<String?>(
                      key: ValueKey('inst_uf_${paisId}_${estadosPais.length}_$estadoId'),
                      initialValue:
                          estadosPais.any((e) => e.id == estadoId) ? estadoId : null,
                      isExpanded: true,
                      decoration: const InputDecoration(labelText: 'Estado (UF)'),
                      items: [
                        const DropdownMenuItem<String?>(value: null, child: Text('Não informado')),
                        ...estadosPais.map(
                          (e) => DropdownMenuItem<String?>(
                            value: e.id,
                            child: Text(e.nome, overflow: TextOverflow.ellipsis),
                          ),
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
                      key: ValueKey('inst_mun_${estadoId}_${municipiosEstado.length}_$municipioId'),
                      initialValue: municipiosEstado.any((m) => m.id == municipioId)
                          ? municipioId
                          : null,
                      isExpanded: true,
                      decoration: InputDecoration(
                        labelText: 'Município',
                        helperText: estadoId == null
                            ? 'Selecione primeiro o Estado (UF)'
                            : null,
                      ),
                      items: [
                        const DropdownMenuItem<String?>(value: null, child: Text('Não informado')),
                        ...municipiosEstado.map(
                          (m) => DropdownMenuItem<String?>(
                            value: m.id,
                            child: Text(m.nome, overflow: TextOverflow.ellipsis),
                          ),
                        ),
                      ],
                      onChanged: (v) => setDialogState(() => municipioId = v),
                    ),
                    const SizedBox(height: 10),
                    DropdownButtonFormField<String?>(
                      key: ValueKey('inst_ti_${_tis.length}_$tiId'),
                      initialValue: _tis.any((t) => t.id == tiId) ? tiId : null,
                      isExpanded: true,
                      decoration: InputDecoration(
                        labelText: 'Terra Indígena (opcional)',
                        helperText: _tis.isEmpty
                            ? 'Padrão: Não vinculada (nenhuma TI cadastrada ainda)'
                            : null,
                      ),
                      items: [
                        const DropdownMenuItem<String?>(value: null, child: Text('Não vinculada')),
                        ..._tis.map(
                          (ti) => DropdownMenuItem<String?>(
                            value: ti.id,
                            child: Text(ti.nome, overflow: TextOverflow.ellipsis),
                          ),
                        ),
                      ],
                      onChanged: (v) => setDialogState(() => tiId = v),
                    ),
                    const SizedBox(height: 10),
                    DropdownButtonFormField<String?>(
                      key: ValueKey('inst_aldeia_${_aldeias.length}_$aldeiaId'),
                      initialValue: _aldeias.any((a) => a.id == aldeiaId) ? aldeiaId : null,
                      isExpanded: true,
                      decoration: InputDecoration(
                        labelText: 'Aldeia (opcional)',
                        helperText: _aldeias.isEmpty
                            ? 'Padrão: Não vinculada (nenhuma Aldeia cadastrada ainda)'
                            : null,
                      ),
                      items: [
                        const DropdownMenuItem<String?>(value: null, child: Text('Não vinculada')),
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
                final latText = latCtrl.text.trim().replaceAll(',', '.');
                final lngText = lngCtrl.text.trim().replaceAll(',', '.');
                if ((latText.isEmpty) != (lngText.isEmpty)) {
                  ScaffoldMessenger.of(ctx).showSnackBar(
                    const SnackBar(
                      content: Text('Informe latitude e longitude juntas ou deixe ambas vazias.'),
                    ),
                  );
                  return;
                }

                final payload = <String, dynamic>{
                  'tipo': tipo,
                  'nome': nomeCtrl.text.trim(),
                  'cnpj': cnpjCtrl.text.trim().isEmpty ? null : cnpjCtrl.text.trim(),
                  'codigo_inep': inepCtrl.text.trim().isEmpty ? null : inepCtrl.text.trim(),
                  'codigo_cnes': cnesCtrl.text.trim().isEmpty ? null : cnesCtrl.text.trim(),
                  'endereco': enderecoCtrl.text.trim().isEmpty ? null : enderecoCtrl.text.trim(),
                  'telefone': telefoneCtrl.text.trim().isEmpty ? null : telefoneCtrl.text.trim(),
                  'email': emailCtrl.text.trim().isEmpty ? null : emailCtrl.text.trim(),
                  'responsavel': respCtrl.text.trim().isEmpty ? null : respCtrl.text.trim(),
                  'latitude': latText.isEmpty ? null : double.tryParse(latText),
                  'longitude': lngText.isEmpty ? null : double.tryParse(lngText),
                  'coordenada_restrita': coordRestrita,
                  'pais_id': paisId,
                  'estado_id': estadoId,
                  'municipio_id': municipioId,
                  'terra_indigena_id': tiId,
                  'aldeia_id': aldeiaId,
                  'observacoes': obsCtrl.text.trim().isEmpty ? null : obsCtrl.text.trim(),
                };

                try {
                  if (existente == null) {
                    await repo.criarInstituicao(payload);
                  } else {
                    await repo.atualizarInstituicao(existente.id, payload);
                  }
                  if (ctx.mounted) Navigator.of(ctx).pop(true);
                } catch (e) {
                  if (!ctx.mounted) return;
                  ScaffoldMessenger.of(ctx).showSnackBar(
                    SnackBar(content: Text('Erro ao salvar instituição: $e')),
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

  Future<void> _excluir(InstituicaoModel item) async {
    final confirmar = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Excluir Instituição'),
        content: Text('Deseja excluir "${item.nome}" (exclusão lógica)?'),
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
      await ref.read(cadastroRepositoryProvider).excluirInstituicao(item.id);
      await _carregarTudo();
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Erro ao excluir instituição: $e')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final podeEscrever = ref.watch(authProvider).hasPermission('cadastro:write');

    return Scaffold(
      appBar: AppBar(
        title: const Text('Instituições e Rede de Apoio'),
        actions: [
          IconButton(
            tooltip: 'Atualizar',
            icon: const Icon(Icons.refresh),
            onPressed: _carregarTudo,
          ),
        ],
      ),
      floatingActionButton: podeEscrever
          ? FloatingActionButton.extended(
              onPressed: () => _abrirFormulario(),
              icon: const Icon(Icons.add),
              label: const Text('Nova Instituição'),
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
                      labelText: 'Buscar por nome, CNPJ, INEP ou CNES',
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
                    initialValue: _tipoFiltro,
                    decoration: const InputDecoration(labelText: 'Tipo'),
                    items: [
                      const DropdownMenuItem<String?>(
                        value: null,
                        child: Text('Todos os tipos'),
                      ),
                      ..._tipos.map(
                        (e) => DropdownMenuItem<String?>(
                          value: e.key,
                          child: Text(e.value, overflow: TextOverflow.ellipsis),
                        ),
                      ),
                    ],
                    onChanged: (v) {
                      _tipoFiltro = v;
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
                          child: Text('Erro ao carregar instituições: $_erro'),
                        ),
                      )
                    : _itens.isEmpty
                        ? const Center(child: Text('Nenhuma instituição cadastrada.'))
                        : ListView.separated(
                            itemCount: _itens.length,
                            separatorBuilder: (_, _) => const Divider(height: 1),
                            itemBuilder: (context, index) {
                              final item = _itens[index];
                              final sub = [
                                _labelTipo(item.tipo),
                                if (item.codigoInep != null) 'INEP: ${item.codigoInep}',
                                if (item.codigoCnes != null) 'CNES: ${item.codigoCnes}',
                                if (item.municipio != null) item.municipio!.nome,
                                if (item.aldeia != null) 'Aldeia: ${item.aldeia!.nome}',
                              ].join(' • ');
                              return ListTile(
                                leading: const Icon(Icons.apartment_outlined),
                                title: Text(item.nome),
                                subtitle: Text(sub),
                                trailing: podeEscrever
                                    ? Row(
                                        mainAxisSize: MainAxisSize.min,
                                        children: [
                                          IconButton(
                                            tooltip: 'Editar',
                                            icon: const Icon(Icons.edit_outlined),
                                            onPressed: () => _abrirFormulario(existente: item),
                                          ),
                                          IconButton(
                                            tooltip: 'Excluir',
                                            icon: const Icon(Icons.delete_outline),
                                            onPressed: () => _excluir(item),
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
